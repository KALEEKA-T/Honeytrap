from fastapi.testclient import TestClient
from honeytrap.api import app

def test_decoy_event_is_persisted_and_assessed(tmp_path, monkeypatch):
    monkeypatch.setenv("HONEYTRAP_DB",str(tmp_path/"events.db"))
    client=TestClient(app)
    lab=client.post("/v1/labs",json={"seed":7,"asset_count":4}).json()
    lab_id=lab["lab_id"]
    event={"asset_id":"asset-000","kind":"decoy_http_request","method":"GET","path":"/","status":200,
      "source":"container-decoy","synthetic":True,"observed_at":"2027-01-02T10:00:00+00:00"}
    response=client.post(f"/v1/labs/{lab_id}/events",json=event)
    assert response.status_code==200
    assert client.get(f"/v1/labs/{lab_id}/events").json()["count"]==1
    assert client.get(f"/v1/labs/{lab_id}/assessment").json()["event_count"]==1

def test_ingest_rejects_non_synthetic_or_unknown_asset(tmp_path, monkeypatch):
    monkeypatch.setenv("HONEYTRAP_DB",str(tmp_path/"events.db"))
    client=TestClient(app)
    lab_id=client.post("/v1/labs",json={"seed":7,"asset_count":3}).json()["lab_id"]
    base={"asset_id":"asset-000","kind":"decoy_http_request","method":"GET","path":"/","status":200,
      "source":"container-decoy","synthetic":False,"observed_at":"2027-01-02T10:00:00+00:00"}
    assert client.post(f"/v1/labs/{lab_id}/events",json=base).status_code==422
    base["synthetic"]=True
    base["asset_id"]="host-outside-lab"
    assert client.post(f"/v1/labs/{lab_id}/events",json=base).status_code==422
