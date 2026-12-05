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

    tamil_nadu = client.get("/api/v1/states/tamil-nadu")
    assert tamil_nadu.status_code == 200
    assert tamil_nadu.json()["integration_status"] == "not_integrated"
    assert tamil_nadu.json()["integration_label"] == "Not integrated"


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
    assert "separation_notice" in detail.json()["physical_progress"]

    csv_res = client.get("/api/v1/expenditure/export.csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "Record ID" in csv_res.text


def test_map_markers_and_chatbot_en_hi(client):
    markers = client.get("/api/v1/geography/map-markers")
    assert markers.status_code == 200
    for m in markers.json():
        assert 6.0 <= m["latitude"] <= 37.5
        assert 68.0 <= m["longitude"] <= 97.5

    en_chat = client.post("/api/v1/chatbot/query", json={"message": "How much funding was released for Odisha?", "language": "en"})
    assert en_chat.status_code == 200
    assert "Odisha" in en_chat.json()["answer"]

    hi_chat = client.post("/api/v1/chatbot/query", json={"message": "कौन से राज्य एकीकृत हैं?", "language": "hi"})
    assert hi_chat.status_code == 200
    assert hi_chat.json()["language"] == "hi"
