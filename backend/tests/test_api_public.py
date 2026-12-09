def test_health_endpoint(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"]["healthy"] is True


def test_all_28_states_and_8_uts_present(client):
    res = client.get("/api/v1/states")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 36
    states = [s for s in items if s["entity_type"] == "state"]
    uts = [s for s in items if s["entity_type"] == "union_territory"]
    assert len(states) == 28
    assert len(uts) == 8

    lakshadweep = client.get("/api/v1/states/lakshadweep")
    assert lakshadweep.status_code == 200
    assert lakshadweep.json()["integration_status"] == "not_integrated"
    assert lakshadweep.json()["integration_label"] == "Not integrated"


def test_dashboard_and_fund_separation(client):
    dash = client.get("/api/v1/dashboard/overview")
    assert dash.status_code == 200
    d = dash.json()
    assert d["total_states_uts_count"] == 36
    assert d["integrated_projects_count"] >= 8
    assert float(d["total_sanctioned"]) > 0
    assert float(d["total_released"]) > 0
    assert float(d["total_recorded_expenditure"]) > 0


def test_projects_and_expenditure_csv_export(client):
    proj_res = client.get("/api/v1/projects")
    assert proj_res.status_code == 200
    items = proj_res.json()["items"]
    assert len(items) >= 8

    detail = client.get(f"/api/v1/projects/{items[0]['id']}")
    assert detail.status_code == 200
    detail_json = detail.json()
    assert "separation_notice" in detail_json["physical_progress"]
    assert len(detail_json["documents"]) >= 1
    assert detail_json["documents"][0]["extracted_text"]
    assert detail_json["source_provenance"]["raw_record_payload"] is not None

    csv_res = client.get("/api/v1/expenditure/export.csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "Record ID" in csv_res.text


def test_map_markers_area_category_and_chatbot_en_hi(client):
    markers = client.get("/api/v1/geography/map-markers")
    assert markers.status_code == 200
    all_markers = markers.json()
    assert len(all_markers) >= 35
    for m in all_markers:
        assert 6.0 <= m["latitude"] <= 37.5
        assert 68.0 <= m["longitude"] <= 97.5
        assert m["evidence_count"] >= 1

    road_markers = client.get("/api/v1/geography/map-markers?category=road")
    assert road_markers.status_code == 200
    assert len(road_markers.json()) >= 5
    assert all(m["category"] == "road" for m in road_markers.json())

    area_markers = client.get(
        "/api/v1/geography/map-markers?center_lat=20.2961&center_lon=85.8245&radius_km=120"
    )
    assert area_markers.status_code == 200
    assert any("Khordha" in (m["district_name"] or "") for m in area_markers.json())

    en_chat = client.post(
        "/api/v1/chatbot/query",
        json={"message": "How much funding was released for Odisha?", "language": "en"},
        headers={"X-Forwarded-For": "10.0.0.10"},
    )
    assert en_chat.status_code == 200
    assert "Odisha" in en_chat.json()["answer"]

    hi_chat = client.post(
        "/api/v1/chatbot/query",
        json={"message": "कौन से राज्य एकीकृत हैं?", "language": "hi"},
        headers={"X-Forwarded-For": "10.0.0.10"},
    )
    assert hi_chat.status_code == 200
    assert hi_chat.json()["language"] == "hi"


def test_chatbot_greeting_and_role_based_software_help(client, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("AI_PROVIDER", "fallback")
    get_settings.cache_clear()

    # Greeting must NOT dump the 34-state national overview
    greet = client.post(
        "/api/v1/chatbot/query",
        json={"message": "hi", "language": "en"},
        headers={"X-Forwarded-For": "10.0.0.11"},
    )
    assert greet.status_code == 200
    greet_ans = greet.json()["answer"]
    assert "JAN NIDHI AI" in greet_ans
    assert "Andaman and Nicobar Islands" not in greet_ans
    assert "Financial Year Comparison" not in greet_ans

    # Guest software question gets guest-appropriate guidance
    guest_help = client.post(
        "/api/v1/chatbot/query",
        json={"message": "how do I login and what is my role?", "language": "en"},
        headers={"X-Forwarded-For": "10.0.0.11"},
    )
    assert guest_help.status_code == 200
    assert "guest" in guest_help.json()["answer"].lower()

    # Authenticated super_administrator gets role-specific admin guidance
    settings = get_settings()
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": settings.ADMIN_BOOTSTRAP_EMAIL, "password": settings.ADMIN_BOOTSTRAP_PASSWORD},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    admin_help = client.post(
        "/api/v1/chatbot/query",
        json={"message": "what admin software features can my role use?", "language": "en"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert admin_help.status_code == 200
    ans_lower = admin_help.json()["answer"].lower()
    assert "super_administrator" in ans_lower or "super administrator" in ans_lower


def test_chatbot_guest_ip_limit_and_user_sliding_window(client, monkeypatch):
    from app.core.config import get_settings
    from app.services import rate_limiter

    # Guest gets max 3 messages per IP
    guest_headers = {"X-Forwarded-For": "203.0.113.55"}
    for i in range(3):
        r = client.post("/api/v1/chatbot/query", json={"message": f"hi {i}", "language": "en"}, headers=guest_headers)
        assert r.status_code == 200
    r4 = client.post("/api/v1/chatbot/query", json={"message": "hi 4th", "language": "en"}, headers=guest_headers)
    assert r4.status_code == 429
    assert "Sign In" in r4.json()["detail"]

    # Logged-in user gets 7 messages per 60s sliding window
    settings = get_settings()
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": settings.ADMIN_BOOTSTRAP_EMAIL, "password": settings.ADMIN_BOOTSTRAP_PASSWORD},
    )
    assert login_res.status_code == 200
    auth_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    fake_now = [2000000000.0]
    monkeypatch.setattr(rate_limiter.time, "time", lambda: fake_now[0])

    for _ in range(7):
        res = client.post("/api/v1/chatbot/query", json={"message": "hi", "language": "en"}, headers=auth_headers)
        assert res.status_code == 200
        fake_now[0] += 5.0  # msgs at +0, +5, +10, +15, +20, +25, +30

    # At +35s, 8th message blocked because 1st was at +0s (< 60s ago)
    blocked = client.post("/api/v1/chatbot/query", json={"message": "hi", "language": "en"}, headers=auth_headers)
    assert blocked.status_code == 429

    # At +61s (61s after 1st msg, 56s after 2nd msg), 8th succeeds and 9th is blocked!
    fake_now[0] = 2000000061.0
    ok_8 = client.post("/api/v1/chatbot/query", json={"message": "hi", "language": "en"}, headers=auth_headers)
    assert ok_8.status_code == 200
    blocked_9 = client.post("/api/v1/chatbot/query", json={"message": "hi", "language": "en"}, headers=auth_headers)
    assert blocked_9.status_code == 429
