"""Local-only API surface. Decisions are advisory and never execute actions."""
from hashlib import sha256
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from honeytrap import store
from honeytrap.core import build_lab, scenario_events, assess, propose
from honeytrap.adaptive import select_profile
from honeytrap.experiments import compare_policies

app = FastAPI(title="HONEYTRAP Research API", version="0.6.0")
_kill_switch = False

class LabRequest(BaseModel):
    seed: int = 7
    asset_count: int = Field(default=8, ge=2, le=50)

class TelemetryEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    asset_id: str = Field(min_length=1, max_length=64)
    kind: str = Field(min_length=1, max_length=64)
    method: str = Field(default="GET", max_length=8)
    path: str = Field(default="/", max_length=160)
    status: int = Field(ge=100, le=599)
    source: str = Field(default="container-decoy", max_length=40)
    synthetic: bool
    profile: str = Field(default="web", pattern="^(web|identity|files)$")
    observed_at: str = Field(min_length=1, max_length=40)

class ExperimentRequest(BaseModel):
    seed: int = 17
    trials: int = Field(default=90, ge=10, le=5000)

@app.get("/health")
def health(): return {"status":"ok","mode":"synthetic-research"}

@app.post("/v1/labs")
def create_lab(request: LabRequest):
    lab_id=str(uuid4()); manifest=build_lab(request.seed,request.asset_count)
    store.save_lab(lab_id,manifest)
    return {"lab_id":lab_id,"manifest":manifest}

def require_lab(lab_id: str):
    record=store.get_lab(lab_id)
    if record is None: raise HTTPException(404,"Lab not found")
    return record

@app.get("/v1/labs/{lab_id}")
def read_lab(lab_id: str): return require_lab(lab_id)

@app.post("/v1/labs/{lab_id}/scenario")
def run_scenario(lab_id: str):
    record=require_lab(lab_id)
    if record["stopped"] or _kill_switch: raise HTTPException(423,"Lab or global control is stopped")
    events=scenario_events(record["manifest"]); store.add_events(lab_id,events)
    return {"inserted_or_replayed":len(events),"events":events}

@app.post("/v1/labs/{lab_id}/events")
def ingest_event(lab_id: str, event: TelemetryEvent):
    record=require_lab(lab_id)
    if record["stopped"] or _kill_switch: raise HTTPException(423,"Lab or global control is stopped")
    if event.synthetic is not True or event.source != "container-decoy":
        raise HTTPException(422,"Only explicitly synthetic container-decoy events are accepted")
    if event.asset_id not in {a["id"] for a in record["manifest"]["assets"]}:
        raise HTTPException(422,"Event asset is outside this lab manifest")
    payload=event.model_dump()
    payload["event_id"]=sha256(f'{lab_id}:{payload["asset_id"]}:{payload["kind"]}:{payload["observed_at"]}:{payload["path"]}'.encode()).hexdigest()[:24]
    store.add_events(lab_id,[payload])
    return {"accepted":True,"event_id":payload["event_id"]}

@app.get("/v1/labs/{lab_id}/events")
def list_events(lab_id: str):
    require_lab(lab_id)
    events=store.get_events(lab_id)
    return {"events":events,"count":len(events)}

@app.get("/v1/labs/{lab_id}/assessment")
def read_assessment(lab_id: str):
    require_lab(lab_id)
    return assess(store.get_events(lab_id))

@app.get("/v1/labs/{lab_id}/adaptive-policy/{asset_id}")
def adaptive_policy(lab_id: str, asset_id: str):
    record=require_lab(lab_id)
    if asset_id not in {a["id"] for a in record["manifest"]["assets"]}:
        raise HTTPException(404,"Asset not found in this lab")
    return select_profile(store.get_events(lab_id),asset_id)

@app.post("/v1/labs/{lab_id}/decision")
def decision(lab_id: str):
    record=require_lab(lab_id); events=store.get_events(lab_id)
    assessment=assess(events)
    proposal=propose(record["manifest"],assessment)
    adaptive=select_profile(events,proposal["target_asset_id"])
    allowed=(not _kill_switch and not record["stopped"] and proposal["scope"]=="synthetic-lab"
      and proposal["reversible"] and proposal["target_asset_id"] in {a["id"] for a in record["manifest"]["assets"]}
      and adaptive["selected_profile"] in {"web","identity","files"})
    return {"proposal":proposal,"adaptive_policy":adaptive,
      "safety":{"approved_for_simulation":allowed,"reason":"allow-listed synthetic target, bounded profile, and reversible proposal" if allowed else "global stop, lab stop, or scope validation failed"}}

@app.post("/v1/labs/{lab_id}/experiments/compare")
def compare_experiment(lab_id: str, request: ExperimentRequest):
    record=require_lab(lab_id)
    if record["stopped"] or _kill_switch: raise HTTPException(423,"Lab or global control is stopped")
    return compare_policies(request.seed,request.trials)

@app.post("/v1/labs/{lab_id}/stop")
def stop(lab_id: str):
    require_lab(lab_id); store.stop_lab(lab_id); return {"stopped":True}

@app.post("/v1/control/kill-switch")
def kill_switch():
    global _kill_switch
    _kill_switch=True
    return {"active":True}

@app.delete("/v1/control/kill-switch")
def release_kill_switch():
    global _kill_switch
    _kill_switch=False
    return {"active":False}

app.mount("/console",StaticFiles(directory=str(Path(__file__).resolve().parent.parent/"console"),html=True),name="console")
