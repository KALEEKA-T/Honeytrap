"""Deterministic synthetic lab, behavioural assessment and policy reasoning."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from hashlib import sha256
import random
from typing import Any

@dataclass(frozen=True)
class Asset:
    id: str
    kind: str
    zone: str
    decoy_value: int

def build_lab(seed: int, asset_count: int) -> dict[str, Any]:
    if not 2 <= asset_count <= 50:
        raise ValueError("asset_count must be between 2 and 50")
    rng = random.Random(seed)
    kinds = ["web", "database", "identity", "file", "workstation"]
    assets = [Asset(f"asset-{i:03d}", kinds[i % len(kinds)], "synthetic-lab", rng.randint(1, 5)) for i in range(asset_count)]
    links = [{"source": assets[i].id, "target": assets[i+1].id, "kind": "synthetic-trust"} for i in range(asset_count-1)]
    return {"seed": seed, "assets": [asdict(a) for a in assets], "links": links}

def scenario_events(lab: dict[str, Any]) -> list[dict[str, Any]]:
    """A deterministic, benign trace; events are not generated from live traffic."""
    events = []
    for i, asset in enumerate(lab["assets"]):
        events.append({"event_id": sha256(f'{lab["seed"]}:{i}'.encode()).hexdigest()[:16],
          "asset_id": asset["id"], "kind": ["service_discovery", "identity_probe", "document_access"][i % 3],
          "source": "synthetic-scenario", "sequence": i, "synthetic": True})
    return events

def assess(events: list[dict[str, Any]]) -> dict[str, Any]:
    kinds = {e["kind"] for e in events}
    score = min(100, len(events) * 8 + (25 if "identity_probe" in kinds else 0) + (20 if "document_access" in kinds else 0))
    stage = "reconnaissance" if score < 35 else "credential-interest" if score < 65 else "lateral-interest"
    return {"score": score, "stage": stage, "evidence": sorted(kinds), "event_count": len(events)}

def propose(lab: dict[str, Any], assessment: dict[str, Any]) -> dict[str, Any]:
    target = next((a for a in lab["assets"] if a["kind"] == "identity"), lab["assets"][0])
    return {"action": "increase_decoy_visibility" if assessment["score"] >= 35 else "observe",
      "target_asset_id": target["id"], "reason": f'Behaviour score {assessment["score"]}; evidence: {", ".join(assessment["evidence"])}',
      "reversible": True, "scope": "synthetic-lab"}
