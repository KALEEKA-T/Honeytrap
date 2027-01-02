"""Evidence-backed deterministic behavioural stage inference."""

from honeytrap.schemas import BehaviourAssessment, InteractionEvent


_STAGE_BY_EVENT = {
    "service_discovery": "reconnaissance",
    "authentication_probe": "credential_probing",
    "credential_interaction": "credential_interaction",
    "resource_exploration": "resource_exploration",
    "data_access_attempt": "data_access_attempt",
}


def infer_behaviour(events: list[InteractionEvent]) -> BehaviourAssessment:
    if not events:
        return BehaviourAssessment(stage="unknown", confidence=0.0, evidence_event_ids=[])

    latest = events[-1]
    stage = _STAGE_BY_EVENT[latest.event_type]
    # Confidence is deliberately conservative and rule-based in the baseline.
    confidence = min(0.55 + 0.1 * (len(events) - 1), 0.9)
    return BehaviourAssessment(
        stage=stage,
        confidence=round(confidence, 2),
        evidence_event_ids=[event.event_id for event in events[-5:]],
    )
