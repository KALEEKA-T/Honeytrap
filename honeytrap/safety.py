"""Independent deny-by-default safety gate for lab-only actions."""

from honeytrap.schemas import ActionProposal, EnvironmentManifest, SafetyDecision


ALLOWED_ACTIONS = {
    "enable_decoy",
    "change_simulated_banner",
    "present_synthetic_resource",
    "increase_instrumentation",
    "reset_environment",
}


def validate_action(
    proposal: ActionProposal, environment: EnvironmentManifest
) -> SafetyDecision:
    if proposal.environment_id != environment.environment_id:
        return SafetyDecision(
            action_id=proposal.action_id, allowed=False,
            reason="Environment mismatch; target is outside the active experiment.",
        )
    if proposal.action_type not in ALLOWED_ACTIONS:
        return SafetyDecision(
            action_id=proposal.action_id, allowed=False,
            reason="Action type is not allow-listed.",
        )
    asset = next(
        (item for item in environment.assets if item.asset_id == proposal.target_asset_id),
        None,
    )
    if asset is None or asset.zone != "lab" or not asset.attributes.get("synthetic"):
        return SafetyDecision(
            action_id=proposal.action_id, allowed=False,
            reason="Target is not a registered synthetic lab asset.",
        )
    if not asset.enabled and proposal.action_type != "enable_decoy":
        return SafetyDecision(
            action_id=proposal.action_id, allowed=False,
            reason="Target asset is disabled.",
        )
    return SafetyDecision(
        action_id=proposal.action_id, allowed=True,
        reason="Action is allow-listed and scoped to a synthetic asset in the active lab.",
    )
