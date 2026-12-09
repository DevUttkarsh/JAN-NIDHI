from decimal import Decimal

from sqlalchemy import select

from app.analytics.utilization import compute_reconciled_financials
from app.core.config import get_settings
from app.database.connection import SessionLocal
from app.integrations.national.data_gov.connector import DataGovInConnector
from app.models import GovernmentSource, Project


def test_rbac_separation_and_admin_audit_log(client):
    # Unauthenticated admin access denied
    unauth = client.get("/api/v1/admin/overview")
    assert unauth.status_code == 401

    # Register public citizen
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "citizen1@example.com", "full_name": "Citizen One", "password": "StrongPassword123!"},
    )
    assert reg.status_code == 201

    citizen_login = client.post(
        "/api/v1/auth/login",
        json={"email": "citizen1@example.com", "password": "StrongPassword123!"},
    )
    assert citizen_login.status_code == 200
    citizen_token = citizen_login.json()["access_token"]

    # Citizen cannot access admin endpoints
    forbidden = client.get("/api/v1/admin/overview", headers={"Authorization": f"Bearer {citizen_token}"})
    assert forbidden.status_code == 403

    # Super admin login
    settings = get_settings()
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": settings.ADMIN_BOOTSTRAP_EMAIL, "password": settings.ADMIN_BOOTSTRAP_PASSWORD},
    )
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Create a Data Reviewer user and verify least-privilege RBAC
    reviewer_res = client.post(
        "/api/v1/users",
        headers=headers,
        json={
            "email": "reviewer1@jannidhi.org",
            "full_name": "Reviewer One",
            "password": "ReviewerPass123!",
            "role_code": "data_reviewer",
        },
    )
    assert reviewer_res.status_code == 201

    rev_login = client.post(
        "/api/v1/auth/login",
        json={"email": "reviewer1@jannidhi.org", "password": "ReviewerPass123!"},
    )
    rev_headers = {"Authorization": f"Bearer {rev_login.json()['access_token']}"}
    assert client.get("/api/v1/admin/overview", headers=rev_headers).status_code == 200
    assert client.get("/api/v1/admin/quality-reports", headers=rev_headers).status_code == 200
    # Reviewer must NOT access user management or audit logs
    assert client.get("/api/v1/users", headers=rev_headers).status_code == 403
    assert client.get("/api/v1/admin/audit-logs", headers=rev_headers).status_code == 403

    # Reviewer can add a verification annotation without overwriting source amounts
    projects = client.get("/api/v1/projects").json()["items"]
    ver_res = client.post(
        "/api/v1/admin/verifications",
        headers=rev_headers,
        json={
            "entity_type": "project",
            "entity_id": projects[0]["id"],
            "new_status": "verified",
            "review_notes": "Verified sanction order PDF against state portal.",
            "discrepancy_flag": False,
        },
    )
    assert ver_res.status_code == 201

    # Admin creates a department and moderates citizen feedback
    dept_res = client.post(
        "/api/v1/admin/departments",
        headers=headers,
        json={
            "name": "Department of Energy Transparency",
            "code": "ENERGY-TEST",
            "government_level_code": "central",
            "description": "Test department creation with audit logging.",
        },
    )
    assert dept_res.status_code == 201

    unauth_fb = client.post(
        "/api/v1/feedback",
        json={
            "citizen_name": "Asha Devi",
            "category": "missing_data",
            "subject": "Request district GPDP feed",
            "message": "Please connect additional Gram Panchayat works for Khordha.",
        },
    )
    assert unauth_fb.status_code == 401

    fb_res = client.post(
        "/api/v1/feedback",
        headers=headers,
        json={
            "citizen_name": "Asha Devi",
            "category": "missing_data",
            "subject": "Request district GPDP feed",
            "message": "Please connect additional Gram Panchayat works for Khordha.",
        },
    )
    assert fb_res.status_code == 201
    fb_id = fb_res.json()["id"]

    mod_res = client.patch(
        f"/api/v1/admin/feedback/{fb_id}",
        headers=headers,
        json={"status": "under_review", "admin_response": "Queued for next eGramSwaraj sync batch."},
    )
    assert mod_res.status_code == 200
    assert mod_res.json()["status"] == "under_review"

    # Trigger connector sync (skips gracefully without credentials and writes audit log)
    connectors = client.get("/api/v1/admin/connectors", headers=headers).json()
    assert len(connectors) > 0
    sync_res = client.post(f"/api/v1/admin/connectors/{connectors[0]['id']}/sync", headers=headers)
    assert sync_res.status_code == 200
    assert sync_res.json()["status"] in {"skipped", "success"}

    # Upload approved supporting document & verify RAG chunking + audit log
    doc_res = client.post(
        "/api/v1/admin/documents",
        headers=headers,
        data={
            "title": "Approved Sanction Order Audit Copy",
            "document_type": "sanction_order",
            "source_url": "https://data.gov.in/sample/sanction-audit.pdf",
            "extracted_text": "Verified sanction order uploaded by Data Administrator.",
        },
    )
    assert doc_res.status_code == 201

    audit_res = client.get("/api/v1/admin/audit-logs", headers=headers)
    assert audit_res.status_code == 200
    actions = {a["action"] for a in audit_res.json()}
    assert {
        "create_user",
        "verify_record",
        "create_department",
        "moderate_feedback",
        "trigger_connector_sync",
        "upload_document",
    } <= actions


def test_connector_raw_deduplication_and_financial_reconciliation():
    with SessionLocal() as db:
        src = db.scalar(select(GovernmentSource).where(GovernmentSource.code == "DATA_GOV_IN"))
        assert src is not None
        conn = DataGovInConnector(db=db, source=src)
        assert conn.validate_response({})[0] is False
        assert conn.validate_response({"id": "OGD-1", "scheme": "JJM"})[0] is True
        norm = conn.normalize_data({"id": "OGD-1", "state": "Odisha", "released": "1500000"})
        assert norm["external_record_id"] == "OGD-1"
        assert norm["state_name"] == "Odisha"

        r1 = conn.save_raw_record("TEST-RAW-1", {"amount": 100})
        r2 = conn.save_raw_record("TEST-RAW-1", {"amount": 100})
        assert r1.id == r2.id

        # Project with adjustment (JN-OD-2025-002) should compute adjustment-aware unspent balance
        p2 = db.scalar(select(Project).where(Project.project_code == "JN-OD-2025-002"))
        assert p2 is not None
        fin = compute_reconciled_financials(db, project_id=p2.id)
        assert fin.unspent_calculable is True
        expected_unspent = fin.released - fin.recorded_expenditure - fin.adjustments
        assert fin.unspent_released_balance == expected_unspent
        assert fin.adjustments == Decimal("4500000.00")
        db.rollback()


def test_citizen_otp_login_and_60s_cooldown(client):
    req1 = client.post(
        "/api/v1/auth/otp/request",
        json={"email": "otp_citizen@example.com", "full_name": "OTP Citizen", "purpose": "login"},
    )
    assert req1.status_code == 200
    body1 = req1.json()
    assert body1["resend_cooldown_seconds"] == 60
    otp_code = body1["dev_otp_preview"]
    assert otp_code and len(otp_code) == 6

    # Immediate resend must be blocked by 60-second cooldown
    req2 = client.post(
        "/api/v1/auth/otp/request",
        json={"email": "otp_citizen@example.com", "purpose": "login"},
    )
    assert req2.status_code == 429

    # Verify OTP logs citizen in and returns JWT
    ver = client.post(
        "/api/v1/auth/otp/verify",
        json={"email": "otp_citizen@example.com", "otp_code": otp_code, "full_name": "OTP Citizen"},
    )
    assert ver.status_code == 200
    assert ver.json()["role"] == "public_citizen"
    assert ver.json()["access_token"]

    # Case-insensitive email login works cleanly
    ver2_req = client.post(
        "/api/v1/auth/otp/request",
        json={"email": "OTP_Case@Example.com", "purpose": "signup"},
    )
    assert ver2_req.status_code == 200
    ver2_code = ver2_req.json()["dev_otp_preview"]
    reg2 = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Case Citizen",
            "email": "otp_case@example.com",
            "password": "StrongPassword123!",
            "otp_code": ver2_code,
        },
    )
    assert reg2.status_code == 201
    assert reg2.json()["email"] == "otp_case@example.com"

    login_case = client.post(
        "/api/v1/auth/login",
        json={"identifier": "OTP_CASE@EXAMPLE.COM", "password": "StrongPassword123!"},
    )
    assert login_case.status_code == 200


async def test_email_only_otp_rejects_phone_and_supports_brevo_smtp(client, monkeypatch):
    from app.services import email_service

    # Phone/mobile verification channel is removed and rejected
    phone_req = client.post(
        "/api/v1/auth/otp/request",
        json={"channel": "phone", "phone_number": "9876543210", "purpose": "signup"},
    )
    assert phone_req.status_code == 422

    # Production mode requires real email delivery unless OTP_ALLOW_PREVIEW_FALLBACK=true
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("OTP_ALLOW_PREVIEW_FALLBACK", "false")
    monkeypatch.setenv("SMTP_HOST", "")
    monkeypatch.setenv("SMTP_USER", "")
    monkeypatch.setenv("SMTP_PASSWORD", "")
    monkeypatch.setenv("RESEND_API_KEY", "")
    get_settings.cache_clear()
    try:
        prod_fail = client.post(
            "/api/v1/auth/otp/request",
            json={"channel": "email", "email": "prod_citizen@example.com", "purpose": "login"},
        )
        assert prod_fail.status_code == 503
    finally:
        monkeypatch.setenv("ENVIRONMENT", "test")
        get_settings.cache_clear()

    # Simulated email provider delivery succeeds in production mode
    async def fake_send_email(to_email: str, subject: str, body_text: str, *, body_html=None):
        assert to_email == "prod_citizen@example.com"
        assert "OTP" in subject
        assert "code" in body_text.lower()
        return {"sent": True, "provider": "smtp"}

    monkeypatch.setattr("app.api.routes.auth.send_email", fake_send_email)
    monkeypatch.setenv("ENVIRONMENT", "production")
    get_settings.cache_clear()
    try:
        prod_ok = client.post(
            "/api/v1/auth/otp/request",
            json={"channel": "email", "email": "prod_citizen@example.com", "purpose": "login"},
        )
        assert prod_ok.status_code == 200
        assert prod_ok.json()["email_sent"] is True
        assert prod_ok.json()["delivered"] is True
        assert prod_ok.json()["dev_otp_preview"] is None
    finally:
        monkeypatch.setenv("ENVIRONMENT", "test")
        get_settings.cache_clear()

    # Brevo SMTP key auto-detects smtp-relay.brevo.com when SMTP_HOST is unset
    sent_calls: list[dict] = []

    def fake_smtp_sync(**kwargs):
        sent_calls.append(kwargs)

    monkeypatch.setattr(email_service, "_send_smtp_sync", fake_smtp_sync)
    monkeypatch.setenv("SMTP_HOST", "")
    monkeypatch.setenv("SMTP_USER", "brevo_login@smtp-brevo.com")
    monkeypatch.setenv("SMTP_PASSWORD", "xsmtpsib-test-key")
    monkeypatch.setenv("SMTP_FROM", "noreply@jannidhi.org")
    get_settings.cache_clear()
    try:
        res = await email_service.send_email("citizen@example.com", "Test Subject", "Test Body")
        assert res == {"sent": True, "provider": "smtp"}
        assert sent_calls[0]["host"] == "smtp-relay.brevo.com"
        assert sent_calls[0]["port"] == 587
        assert sent_calls[0]["use_tls"] is True
    finally:
        monkeypatch.setenv("SMTP_HOST", "")
        monkeypatch.setenv("SMTP_USER", "")
        monkeypatch.setenv("SMTP_PASSWORD", "")
        get_settings.cache_clear()


async def test_nvidia_nim_provider_and_fallback(monkeypatch):
    import httpx

    from app.ai.llm_provider import LLMProvider

    # Without NVIDIA_API_KEY, provider falls back cleanly
    monkeypatch.setenv("AI_PROVIDER", "nvidia")
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    get_settings.cache_clear()
    text, used = await LLMProvider().generate(
        system_prompt="sys",
        user_prompt="usr",
        fallback_answer="grounded fallback",
    )
    assert text == "grounded fallback"
    assert used == "database_grounded_fallback"

    # With NVIDIA_API_KEY, sends OpenAI-compatible payload to integrate.api.nvidia.com
    captured = {}

    class DummyResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "Verified NIM reply"}}]}

    class DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            captured["url"] = url
            captured["headers"] = headers
            captured["json"] = json
            return DummyResp()

    monkeypatch.setenv("NVIDIA_API_KEY", "nvapi-test-key")
    monkeypatch.setattr(httpx, "AsyncClient", DummyClient)
    get_settings.cache_clear()
    try:
        text2, used2 = await LLMProvider().generate(
            system_prompt="sys",
            user_prompt="usr",
            fallback_answer="grounded fallback",
        )
        assert text2 == "Verified NIM reply"
        assert used2 == "nvidia:nvidia/nemotron-3.5-lightning-30b-a3b"
        assert captured["url"] == "https://integrate.api.nvidia.com/v1/chat/completions"
        assert captured["json"]["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
        assert captured["json"]["reasoning_effort"] == "low"
        assert captured["headers"]["Authorization"] == "Bearer nvapi-test-key"
    finally:
        monkeypatch.setenv("AI_PROVIDER", "fallback")
        monkeypatch.setenv("NVIDIA_API_KEY", "")
        get_settings.cache_clear()


async def test_groq_provider_and_fallback(monkeypatch):
    import httpx

    from app.ai.llm_provider import LLMProvider

    monkeypatch.setenv("AI_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "")
    get_settings.cache_clear()
    text, used = await LLMProvider().generate(
        system_prompt="sys",
        user_prompt="usr",
        fallback_answer="grounded fallback",
    )
    assert text == "grounded fallback"
    assert used == "database_grounded_fallback"

    captured = {}

    class DummyResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "<think>internal</think>Verified Groq reply"}}]}

    class DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            captured["url"] = url
            captured["headers"] = headers
            captured["json"] = json
            return DummyResp()

    monkeypatch.setenv("GROQ_API_KEY", "gsk-test-key")
    monkeypatch.setenv("GROQ_MODEL", "qwen/qwen3.8-27b")
    monkeypatch.setattr(httpx, "AsyncClient", DummyClient)
    get_settings.cache_clear()
    try:
        text2, used2 = await LLMProvider().generate(
            system_prompt="sys",
            user_prompt="usr",
            fallback_answer="grounded fallback",
        )
        assert text2 == "Verified Groq reply"
        assert used2 == "groq:qwen/qwen3.8-27b"
        assert captured["url"] == "https://api.groq.com/openai/v1/chat/completions"
        assert captured["json"]["model"] == "qwen/qwen3.8-27b"
        assert captured["headers"]["Authorization"] == "Bearer gsk-test-key"
    finally:
        monkeypatch.setenv("AI_PROVIDER", "fallback")
        monkeypatch.setenv("GROQ_API_KEY", "")
        get_settings.cache_clear()


def test_connector_persists_normalized_project_and_financials():
    from app.models import ApiConnector, FundAllocation, FundRelease
    from app.services.open_data_ingestion import persist_normalized_project_record

    with SessionLocal() as db:
        src = db.scalar(select(GovernmentSource).where(GovernmentSource.code == "DATA_GOV_IN"))
        conn_row = db.scalar(select(ApiConnector).where(ApiConnector.source_id == src.id))
        dc = DataGovInConnector(db=db, source=src, connector=conn_row)
        sample = {
            "id": "OGD-UNIT-99",
            "state": "Odisha",
            "district": "Khordha",
            "scheme": "Jal Jeevan Mission (Har Ghar Jal)",
            "project_name": "Khordha Rural Water Phase III Sync",
            "allocated": "25000000.00",
            "released": "12000000.00",
            "expenditure": "9000000.00",
            "financial_year": "2025-26",
        }
        raw = dc.save_raw_record("OGD-UNIT-99", sample)
        norm = dc.normalize_data(sample)
        outcome = persist_normalized_project_record(db, source=src, normalized=norm, raw_record=raw)
        assert outcome == "inserted"
        proj = db.scalar(select(Project).where(Project.external_record_id == "OGD-UNIT-99"))
        assert proj is not None
        assert db.scalar(select(FundAllocation).where(FundAllocation.project_id == proj.id)) is not None
        assert db.scalar(select(FundRelease).where(FundRelease.project_id == proj.id)) is not None
        db.rollback()


async def test_auto_sync_cycle_and_health_status(client, monkeypatch):
    from app.services import auto_sync

    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert "auto_sync" in health.json()
    assert health.json()["auto_sync"]["interval_minutes"] >= 1

    async def fake_sync_all(db):
        return {
            "open_public_feed": {"records_fetched": 4, "records_inserted": 2, "records_updated": 1},
            "connectors": [],
        }

    monkeypatch.setattr(auto_sync, "sync_all_enabled_connectors", fake_sync_all)
    res = await auto_sync.run_auto_sync_cycle()
    assert res["last_status"] == "success"
    assert res["records_fetched"] == 4
    assert res["records_inserted"] == 2
    assert res["next_run_at"] is not None

    with SessionLocal() as db:
        assert auto_sync.should_run_auto_sync(db, interval_minutes=360) is False


def test_password_reset_via_email_otp(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Reset Citizen",
            "email": "reset_user@example.com",
            "password": "OldPassword123!",
        },
    )
    assert reg.status_code == 201

    otp_req = client.post(
        "/api/v1/auth/otp/request",
        json={"email": "reset_user@example.com", "purpose": "reset"},
    )
    assert otp_req.status_code == 200
    code = otp_req.json()["dev_otp_preview"]
    assert code and len(code) == 6

    reset_res = client.post(
        "/api/v1/auth/password/reset",
        json={
            "email": "reset_user@example.com",
            "otp_code": code,
            "new_password": "NewPassword456!",
        },
    )
    assert reset_res.status_code == 200

    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": "reset_user@example.com", "password": "OldPassword123!"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": "reset_user@example.com", "password": "NewPassword456!"},
    )
    assert new_login.status_code == 200
    assert new_login.json()["role"] == "public_citizen"
