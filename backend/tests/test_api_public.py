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

    en_chat = client.post("/api/v1/chatbot/query", json={"message": "How much funding was released for Odisha?", "language": "en"})
    assert en_chat.status_code == 200
    assert "Odisha" in en_chat.json()["answer"]

    hi_chat = client.post("/api/v1/chatbot/query", json={"message": "कौन से राज्य एकीकृत हैं?", "language": "hi"})
    assert hi_chat.status_code == 200
    assert hi_chat.json()["language"] == "hi"
