"""Minimal research API for the first HONEYTRAP vertical slice."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from honeytrap.generator import generate_environment
from honeytrap.inference import infer_behaviour
from honeytrap.orchestrator import execute_action, rollback_action
from honeytrap.policy import propose_action
from honeytrap.safety import validate_action
from honeytrap.schemas import EnvironmentManifest, InteractionEvent

app = FastAPI(
    title="HONEYTRAP Research API",
    version="0.1.0",
    description="Local synthetic cyber deception research prototype. Not production-hardened.",
)

environments: dict[str, EnvironmentManifest] = {}
events: dict[str, list[InteractionEvent]] = {}
executions: dict[str, dict] = {}


class GenerateRequest(BaseModel):
    seed: int = 2027
    asset_count: int = Field(default=5, ge=2, le=50)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "honeytrap-api"}


@app.post("/environments/generate", response_model=EnvironmentManifest)
def create_environment(request: GenerateRequest) -> EnvironmentManifest:
    environment = generate_environment(request.seed, request.asset_count)
    environments[environment.environment_id] = environment
    events[environment.environment_id] = []
    return environment


@app.post("/environments/{environment_id}/events")
def record_event(environment_id: str, event: InteractionEvent) -> dict:
    if environment_id not in environments:
        raise HTTPException(status_code=404, detail="Environment not found.")
    if event.environment_id != environment_id:
        raise HTTPException(status_code=400, detail="Event environment mismatch.")
    if not any(a.asset_id == event.target_asset_id for a in environments[environment_id].assets):
        raise HTTPException(status_code=400, detail="Unknown target asset.")
    stream = events[environment_id]
    if any(existing.event_id == event.event_id for existing in stream):
        return {"status": "duplicate_ignored", "event_id": event.event_id}
    stream.append(event)
    return {"status": "accepted", "event_id": event.event_id}


@app.post("/environments/{environment_id}/decision")
def make_decision(environment_id: str) -> dict:
    environment = environments.get(environment_id)
    if environment is None:
        raise HTTPException(status_code=404, detail="Environment not found.")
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
    environment = environments.get(environment_id)
    if environment is None:
        raise HTTPException(status_code=404, detail="Environment not found.")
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
    environment = environments.get(record["environment_id"])
    if environment is None:
        raise HTTPException(status_code=404, detail="Environment not found.")
    result = rollback_action(
        environment, record["target_asset_id"], record["previous_state"]
    )
    del executions[action_id]
    return {"action_id": action_id, **result}
