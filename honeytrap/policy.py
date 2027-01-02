"""Explainable baseline deception policy."""

from uuid import uuid4

from honeytrap.schemas import ActionProposal, BehaviourAssessment, EnvironmentManifest


def propose_action(
    environment: EnvironmentManifest, assessment: BehaviourAssessment
) -> ActionProposal:
    target = next((asset for asset in environment.assets if asset.enabled), None)
    if target is None:
        raise ValueError("environment has no enabled assets")

    if assessment.stage in {"reconnaissance", "credential_probing"}:
        action_type = "enable_decoy"
        rationale = (
            f"Observed {assessment.stage}; enable an additional synthetic decoy "
            "to observe subsequent interaction."
        )
    elif assessment.stage in {"credential_interaction", "resource_exploration"}:
        action_type = "present_synthetic_resource"
        rationale = (
            f"Observed {assessment.stage}; present a fabricated resource "
            "inside the current lab to measure follow-on interaction."
        )
    else:
        action_type = "increase_instrumentation"
        rationale = "Increase telemetry detail for the current synthetic asset."

    return ActionProposal(
        action_id=f"act-{uuid4().hex[:12]}",
        environment_id=environment.environment_id,
        target_asset_id=target.asset_id,
        action_type=action_type,
        rationale=rationale,
    )
