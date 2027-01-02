"""Local research API for the HONEYTRAP synthetic deception lab."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from honeytrap.experiments import ExperimentController, build_scenario_events
from honeytrap.generator import generate_environment
from honeytrap.inference import infer_behaviour
from honeytrap.orchestrator import execute_action, rollback_action
from honeytrap.policy import propose_action
from honeytrap.safety import validate_action
from honeytrap.schemas import EnvironmentManifest, InteractionEvent

app = FastAPI(
    title="HONEYTRAP Research API",
    version="0.2.0",
    description="Local synthetic cyber deception research prototype. Not production-hardened.",
)

environments: dict[str, EnvironmentManifest] = {}
events: dict[str, list[InteractionEvent]] = {}
executions: dict[str, dict] = {}
controller = ExperimentController()


class GenerateRequest(BaseModel):
    seed: int = 2027
    asset_count: int = Field(default=5, ge=2, le=50)


class StopRequest(BaseModel):
    reason: str = Field(default="operator_stop", max_length=160)


def get_environment(environment_id: str) -> EnvironmentManifest:
    environment = environments.get(environment_id)
    if environment is None:
        raise HTTPException(status_code=404, detail="Environment not found.")
    return environment


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "honeytrap-api",
        "global_kill_switch": controller.global_kill_switch,
    }


@app.post("/environments/generate", response_model=EnvironmentManifest)
def create_environment(request: GenerateRequest) -> EnvironmentManifest:
    environment = generate_environment(request.seed, request.asset_count)
    environments[environment.environment_id] = environment
    events[environment.environment_id] = []
    controller.register(environment)
    return environment


@app.get("/environments/{environment_id}/status")
def experiment_status(environment_id: str) -> dict:
    get_environment(environment_id)
    try:
        return controller.status(environment_id).model_dump(mode="json")
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/environments/{environment_id}/stop")
def stop_experiment(environment_id: str, request: StopRequest) -> dict:
    get_environment(environment_id)
    try:
        return controller.stop(environment_id, request.reason).model_dump(mode="json")
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/environments/{environment_id}/reset")
def reset_experiment(environment_id: str) -> dict:
    get_environment(environment_id)
    try:
        restored = controller.reset(environment_id)
        environments[environment_id] = restored
        events[environment_id] = []
        for action_id, record in list(executions.items()):
            if record["environment_id"] == environment_id:
                del executions[action_id]
        status = controller.mark_reset(environment_id)
        return {
            "status": "reset",
            "environment": restored.model_dump(mode="json"),
            "experiment_status": status.model_dump(mode="json"),
        }
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/control/kill-switch/activate")
def activate_global_kill_switch(request: StopRequest) -> dict:
    controller.activate_global_kill_switch(request.reason)
    return {
        "status": "global_kill_switch_active",
        "experiments_stopped": len(environments),
    }


@app.post("/control/kill-switch/release")
def release_global_kill_switch() -> dict:
    controller.release_global_kill_switch()
    return {
        "status": "global_kill_switch_released",
        "note": "Previously stopped experiments remain stopped; reset each one explicitly.",
    }


@app.post("/environments/{environment_id}/events")
def record_event(environment_id: str, event: InteractionEvent) -> dict:
    environment = get_environment(environment_id)
    if event.environment_id != environment_id:
        raise HTTPException(status_code=400, detail="Event environment mismatch.")
    if not any(a.asset_id == event.target_asset_id for a in environment.assets):
        raise HTTPException(status_code=400, detail="Unknown target asset.")
    try:
        controller.ensure_active(environment_id)
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    stream = events[environment_id]
    if any(existing.event_id == event.event_id for existing in stream):
        return {"status": "duplicate_ignored", "event_id": event.event_id}
    stream.append(event)
    controller.record_event(environment_id, len(stream))
    return {"status": "accepted", "event_id": event.event_id}


@app.post("/environments/{environment_id}/scenario/run")
def run_benign_scenario(environment_id: str) -> dict:
    environment = get_environment(environment_id)
    try:
        controller.ensure_active(environment_id)
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    stream = events[environment_id]
    generated = build_scenario_events(environment)
    accepted = []
    for event in generated:
        if not any(existing.event_id == event.event_id for existing in stream):
            stream.append(event)
            accepted.append(event.event_id)
    controller.record_event(environment_id, len(stream))
    return {
        "status": "scenario_completed",
        "scenario": "enterprise-discovery-v1",
        "accepted_event_ids": accepted,
        "total_event_count": len(stream),
        "synthetic_only": True,
    }


@app.post("/environments/{environment_id}/decision")
def make_decision(environment_id: str) -> dict:
    environment = get_environment(environment_id)
    try:
        controller.ensure_active(environment_id)
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    assessment = infer_behaviour(events[environment_id])
    proposal = propose_action(environment, assessment)
    safety = validate_action(proposal, environment)
    return {
        "assessment": assessment.model_dump(mode="json"),
        "proposal": proposal.model_dump(mode="json"),
        "safety_decision": safety.model_dump(mode="json"),
    }


@app.post("/environments/{environment_id}/execute")
def execute_latest_policy(environment_id: str) -> dict:
    environment = get_environment(environment_id)
    try:
        controller.ensure_active(environment_id)
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    assessment = infer_behaviour(events[environment_id])
    proposal = propose_action(environment, assessment)
    safety = validate_action(proposal, environment)
    if not safety.allowed:
        raise HTTPException(status_code=403, detail=safety.reason)
    result = execute_action(proposal, safety, environment)
    executions[proposal.action_id] = {
        "environment_id": environment_id,
        "target_asset_id": result["target_asset_id"],
        "previous_state": result["previous_state"],
    }
    return result


@app.post("/actions/{action_id}/rollback")
def rollback_executed_action(action_id: str) -> dict:
    record = executions.get(action_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Executed action not found.")
    environment = get_environment(record["environment_id"])
    result = rollback_action(
        environment, record["target_asset_id"], record["previous_state"]
    )
    del executions[action_id]
    return {"action_id": action_id, **result}
