"""In-memory, reversible executor for the first lab-only action set."""

from honeytrap.schemas import ActionProposal, Asset, EnvironmentManifest, SafetyDecision


def execute_action(
    proposal: ActionProposal,
    decision: SafetyDecision,
    environment: EnvironmentManifest,
) -> dict:
    if not decision.allowed:
        raise PermissionError(decision.reason)
    if proposal.environment_id != environment.environment_id:
        raise PermissionError("Environment changed after safety validation.")

    target = next(
        (asset for asset in environment.assets if asset.asset_id == proposal.target_asset_id),
        None,
    )
    if target is None or target.zone != "lab" or not target.attributes.get("synthetic"):
        raise PermissionError("Target is no longer a registered synthetic lab asset.")

    previous = target.model_dump()
    if proposal.action_type == "enable_decoy":
        target.enabled = True
        target.attributes["deception_enabled"] = True
    elif proposal.action_type == "change_simulated_banner":
        target.attributes["simulated_banner"] = str(
            proposal.parameters.get("banner", "Synthetic service")
        )[:120]
    elif proposal.action_type == "present_synthetic_resource":
        target.attributes["presented_resource"] = "fabricated-research-document"
    elif proposal.action_type == "increase_instrumentation":
        target.attributes["instrumentation"] = "verbose"
    elif proposal.action_type == "reset_environment":
        target.enabled = True
        target.attributes.pop("presented_resource", None)
        target.attributes.pop("simulated_banner", None)
        target.attributes.pop("deception_enabled", None)
    else:
        raise PermissionError("Unsupported action.")

    return {
        "action_id": proposal.action_id,
        "status": "executed",
        "target_asset_id": target.asset_id,
        "previous_state": previous,
        "current_state": target.model_dump(),
        "rollback_supported": True,
    }


def rollback_action(
    environment: EnvironmentManifest, target_asset_id: str, previous_state: dict
) -> dict:
    """Restore one synthetic asset to its exact pre-action state."""
    current = next(
        (asset for asset in environment.assets if asset.asset_id == target_asset_id),
        None,
    )
    if current is None or current.zone != "lab" or not current.attributes.get("synthetic"):
        raise PermissionError("Rollback target is not a registered synthetic lab asset.")

    restored = Asset.model_validate(previous_state)
    if restored.asset_id != target_asset_id or restored.zone != "lab":
        raise PermissionError("Rollback snapshot does not match the synthetic target.")

    index = environment.assets.index(current)
    environment.assets[index] = restored
    return {"status": "rolled_back", "target_asset_id": target_asset_id}
