"""Explainable, bounded adaptive decoy selection from synthetic observations."""
from __future__ import annotations
from collections import defaultdict
from typing import Any

SIGNAL_WEIGHTS: dict[str, dict[str, float]] = {
    "service_discovery": {"web": 1.0}, "http_get_root": {"web": 1.0},
    "identity_probe": {"identity": 3.0}, "auth_surface_probe": {"identity": 2.0},
    "mfa_probe": {"identity": 2.5}, "document_access": {"files": 3.0},
    "share_probe": {"files": 2.0}, "file_index_probe": {"files": 2.5},
}
PROFILES = ("web", "identity", "files")


def select_profile(events: list[dict[str, Any]], asset_id: str, *,
                   minimum_events: int = 2, confidence_threshold: float = 0.55,
                   decay: float = 0.85) -> dict[str, Any]:
    """Select an inert synthetic decoy using per-asset, recency-weighted evidence."""
    if minimum_events < 1:
        raise ValueError("minimum_events must be at least 1")
    if not 0.0 <= confidence_threshold <= 1.0:
        raise ValueError("confidence_threshold must be between 0 and 1")
    if not 0.0 < decay <= 1.0:
        raise ValueError("decay must be greater than 0 and at most 1")
    relevant = [event for event in events if event.get("asset_id") == asset_id]
    scores = {profile: 0.0 for profile in PROFILES}
    evidence: dict[str, list[str]] = defaultdict(list)
    for age, event in enumerate(reversed(relevant)):
        kind = str(event.get("kind", ""))
        for profile, signal_weight in SIGNAL_WEIGHTS.get(kind, {}).items():
            scores[profile] += signal_weight * decay ** age
            evidence[profile].append(kind)
    total = sum(scores.values())
    ranked = sorted(PROFILES, key=lambda profile: (-scores[profile], profile))
    winner = ranked[0]
    confidence = scores[winner] / total if total else 0.0
    enough = len(relevant) >= minimum_events
    selected = winner if enough and confidence >= confidence_threshold else "web"
    return {
        "asset_id": asset_id, "selected_profile": selected,
        "candidate_profile": winner if total else "web",
        "confidence": round(confidence, 4),
        "scores": {key: round(value, 4) for key, value in scores.items()},
        "evidence": {key: values for key, values in evidence.items()},
        "observation_count": len(relevant),
        "decision": "adaptive" if selected == winner and enough else "safe-default",
        "constraints": {"synthetic_only": True, "allowed_profiles": list(PROFILES),
                        "minimum_events": minimum_events,
                        "confidence_threshold": confidence_threshold},
    }
