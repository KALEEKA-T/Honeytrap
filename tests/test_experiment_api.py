from fastapi.testclient import TestClient
from honeytrap.api import app

def test_compare_endpoint_returns_explicit_synthetic_metrics(tmp_path,monkeypatch):
    monkeypatch.setenv("HONEYTRAP_DB",str(tmp_path/"compare.db"))
    client=TestClient(app)
    lab_id=client.post("/v1/labs",json={"seed":7,"asset_count":8}).json()["lab_id"]
    result=client.post(f"/v1/labs/{lab_id}/experiments/compare",json={"seed":17,"trials":90})
    assert result.status_code==200
    payload=result.json()
    assert payload["mode"]=="synthetic-deterministic-policy-evaluation"
    assert payload["metrics"]["adaptive_match_rate"] > payload["metrics"]["static_match_rate"]
    assert len(payload["trial_results"])==90

def test_compare_endpoint_rejects_stopped_lab(tmp_path,monkeypatch):
    monkeypatch.setenv("HONEYTRAP_DB",str(tmp_path/"compare.db"))
    client=TestClient(app)
    lab_id=client.post("/v1/labs",json={"seed":7,"asset_count":8}).json()["lab_id"]
    client.post(f"/v1/labs/{lab_id}/stop")
    assert client.post(f"/v1/labs/{lab_id}/experiments/compare",json={"seed":1,"trials":10}).status_code==423
