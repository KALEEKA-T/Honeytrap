from honeytrap.generator import generate_environment
from honeytrap.inference import infer_behaviour
from honeytrap.policy import propose_action
from honeytrap.safety import validate_action
from honeytrap.schemas import ActionProposal, InteractionEvent


def test_generator_is_deterministic():
    first = generate_environment(seed=7, asset_count=4)
    second = generate_environment(seed=7, asset_count=4)
    assert first.environment_id == second.environment_id
    assert [a.name for a in first.assets] == [a.name for a in second.assets]
    assert all(a.zone == "lab" and a.attributes["synthetic"] for a in first.assets)


def test_generator_rejects_unsafe_size():
    try:
        generate_environment(seed=1, asset_count=1000)
    except ValueError as exc:
        assert "asset_count" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_inference_and_policy_are_evidence_backed():
    env = generate_environment(seed=9)
    event = InteractionEvent(
        event_id="evt-1",
        environment_id=env.environment_id,
        target_asset_id=env.assets[0].asset_id,
        event_type="service_discovery",
    )
    assessment = infer_behaviour([event])
    proposal = propose_action(env, assessment)
    assert assessment.stage == "reconnaissance"
    assert assessment.evidence_event_ids == ["evt-1"]
    assert proposal.action_type == "enable_decoy"


def test_safety_gate_allows_scoped_synthetic_action():
    env = generate_environment(seed=11)
    proposal = ActionProposal(
        action_id="act-1",
        environment_id=env.environment_id,
        target_asset_id=env.assets[0].asset_id,
        action_type="enable_decoy",
        rationale="test",
    )
    decision = validate_action(proposal, env)
    assert decision.allowed is True


def test_safety_gate_denies_wrong_environment_and_unknown_target():
    env = generate_environment(seed=12)
    proposal = ActionProposal(
        action_id="act-2",
        environment_id="lab-not-this-one",
        target_asset_id="asset-999",
        action_type="enable_decoy",
        rationale="test",
    )
    decision = validate_action(proposal, env)
    assert decision.allowed is False
    assert "Environment mismatch" in decision.reason
