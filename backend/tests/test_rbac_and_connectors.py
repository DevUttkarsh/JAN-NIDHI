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

    fb_res = client.post(
        "/api/v1/feedback",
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
