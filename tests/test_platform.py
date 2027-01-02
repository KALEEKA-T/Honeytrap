from fastapi.testclient import TestClient
from honeytrap.api import app
from honeytrap.core import build_lab, scenario_events, assess

def test_lab_is_deterministic():
    assert build_lab(9,5)==build_lab(9,5)

def test_synthetic_scenario_and_assessment():
    lab=build_lab(2,6); events=scenario_events(lab)
    result=assess(events)
    assert all(e["synthetic"] for e in events)
    assert result["event_count"]==6
    assert result["score"] <= 100

def test_api_flow(tmp_path, monkeypatch):
    monkeypatch.setenv("HONEYTRAP_DB",str(tmp_path/"test.db"))
    client=TestClient(app)
    created=client.post("/v1/labs",json={"seed":3,"asset_count":5})
    assert created.status_code==200
    lab_id=created.json()["lab_id"]
    assert client.post(f"/v1/labs/{lab_id}/scenario").status_code==200
    assert client.get(f"/v1/labs/{lab_id}/assessment").json()["event_count"]==5
    decision=client.post(f"/v1/labs/{lab_id}/decision").json()
    assert decision["proposal"]["scope"]=="synthetic-lab"
    assert decision["safety"]["approved_for_simulation"] is True
    assert client.post(f"/v1/labs/{lab_id}/stop").json()["stopped"] is True
    assert client.post(f"/v1/labs/{lab_id}/scenario").status_code==423
