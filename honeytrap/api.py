"""Local-only API surface. Decisions are advisory and never execute actions."""
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from honeytrap import store
from honeytrap.core import build_lab, scenario_events, assess, propose

app = FastAPI(title="HONEYTRAP Research API", version="0.1.0")
_kill_switch = False

class LabRequest(BaseModel):
    seed: int = 7
    asset_count: int = Field(default=8, ge=2, le=50)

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

@app.get("/v1/labs/{lab_id}/assessment")
def read_assessment(lab_id: str):
    require_lab(lab_id)
    return assess(store.get_events(lab_id))

@app.post("/v1/labs/{lab_id}/decision")
def decision(lab_id: str):
    record=require_lab(lab_id); assessment=assess(store.get_events(lab_id))
    proposal=propose(record["manifest"],assessment)
    allowed=(not _kill_switch and not record["stopped"] and proposal["scope"]=="synthetic-lab"
      and proposal["reversible"] and proposal["target_asset_id"] in {a["id"] for a in record["manifest"]["assets"]})
    return {"proposal":proposal,"safety":{"approved_for_simulation":allowed,"reason":"allow-listed synthetic target and reversible action" if allowed else "global stop, lab stop, or scope validation failed"}}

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
