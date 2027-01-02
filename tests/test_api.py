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
    assert len(body["links"]) == 2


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


def test_scenario_stop_and_reset_lifecycle():
    environment = client.post(
        "/environments/generate", json={"seed": 41, "asset_count": 4}
    ).json()
    env_id = environment["environment_id"]

    scenario = client.post(f"/environments/{env_id}/scenario/run")
    assert scenario.status_code == 200
    assert scenario.json()["synthetic_only"] is True
    assert scenario.json()["total_event_count"] == 4

    stopped = client.post(
        f"/environments/{env_id}/stop", json={"reason": "test stop"}
    )
    assert stopped.status_code == 200
    assert stopped.json()["state"] == "stopped"
    assert client.post(f"/environments/{env_id}/scenario/run").status_code == 409
    assert client.post(
        f"/environments/{env_id}/events",
        json={
            "event_id": "after-stop",
            "environment_id": env_id,
            "target_asset_id": environment["assets"][0]["asset_id"],
            "event_type": "service_discovery",
        },
    ).status_code == 409

    reset = client.post(f"/environments/{env_id}/reset")
    assert reset.status_code == 200
    assert reset.json()["experiment_status"]["state"] == "active"
    assert reset.json()["environment"]["assets"][0]["attributes"] == {
        "synthetic": True,
        "seed": 41,
    }


def test_global_kill_switch_blocks_all_experiments_until_release_and_reset():
    first = client.post(
        "/environments/generate", json={"seed": 51, "asset_count": 2}
    ).json()
    second = client.post(
        "/environments/generate", json={"seed": 52, "asset_count": 2}
    ).json()

    activated = client.post(
        "/control/kill-switch/activate", json={"reason": "test global stop"}
    )
    assert activated.status_code == 200
    assert client.get("/health").json()["global_kill_switch"] is True
    assert client.post(
        f"/environments/{first['environment_id']}/scenario/run"
    ).status_code == 409
    assert client.post(
        f"/environments/{second['environment_id']}/scenario/run"
    ).status_code == 409

    assert client.post("/control/kill-switch/release").status_code == 200
    assert client.post(
        f"/environments/{first['environment_id']}/scenario/run"
    ).status_code == 409
    assert client.post(
        f"/environments/{first['environment_id']}/reset"
    ).status_code == 200
    assert client.post(
        f"/environments/{first['environment_id']}/scenario/run"
    ).status_code == 200
