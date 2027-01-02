from fastapi.testclient import TestClient

from honeytrap.api import app

client = TestClient(app)


def test_health_and_generate_environment():
    assert client.get("/health").json()["status"] == "ok"
    response = client.post(
        "/environments/generate",
        json={"seed": 2027, "asset_count": 3},
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body["assets"]) == 3
    assert body["assets"][0]["zone"] == "lab"


def test_event_decision_execution_and_rollback():
    environment = client.post(
        "/environments/generate", json={"seed": 31, "asset_count": 3}
    ).json()
    env_id = environment["environment_id"]
    target_id = environment["assets"][0]["asset_id"]
    event = {
        "event_id": "event-api-1",
        "environment_id": env_id,
        "target_asset_id": target_id,
        "event_type": "service_discovery",
    }
    assert client.post(f"/environments/{env_id}/events", json=event).status_code == 200
    duplicate = client.post(f"/environments/{env_id}/events", json=event)
    assert duplicate.json()["status"] == "duplicate_ignored"

    decision = client.post(f"/environments/{env_id}/decision")
    assert decision.status_code == 200
    assert decision.json()["safety_decision"]["allowed"] is True

    execution = client.post(f"/environments/{env_id}/execute")
    assert execution.status_code == 200
    result = execution.json()
    assert result["rollback_supported"] is True
    assert result["current_state"]["attributes"]["deception_enabled"] is True

    rollback = client.post(f"/actions/{result['action_id']}/rollback")
    assert rollback.status_code == 200
    assert rollback.json()["status"] == "rolled_back"
    assert client.post(f"/actions/{result['action_id']}/rollback").status_code == 404
