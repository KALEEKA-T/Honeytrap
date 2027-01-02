from honeytrap.experiments import ExperimentController, build_scenario_events
from honeytrap.generator import generate_environment


def test_topology_is_connected_and_reproducible():
    first = generate_environment(seed=2027, asset_count=5)
    second = generate_environment(seed=2027, asset_count=5)
    assert first.environment_id == second.environment_id
    assert [a.model_dump() for a in first.assets] == [
        a.model_dump() for a in second.assets
    ]
    assert [link.model_dump() for link in first.links] == [
        link.model_dump() for link in second.links
    ]
    assert len(first.links) == 4
    ids = {asset.asset_id for asset in first.assets}
    assert all(
        link.source_asset_id in ids and link.target_asset_id in ids
        for link in first.links
    )


def test_scenario_trace_is_deterministic_and_lab_scoped():
    env = generate_environment(seed=18, asset_count=3)
    first = build_scenario_events(env)
    second = build_scenario_events(env)
    assert [event.model_dump() for event in first] == [
        event.model_dump() for event in second
    ]
    assert all(event.environment_id == env.environment_id for event in first)
    assert all(event.details["synthetic"] for event in first)


def test_stop_blocks_events_and_reset_restores_baseline():
    env = generate_environment(seed=21, asset_count=4)
    controller = ExperimentController()
    controller.register(env)
    baseline = env.model_dump()
    env.assets[0].attributes["deception_enabled"] = True
    stopped = controller.stop(env.environment_id, "manual safety test")
    assert stopped.state == "stopped"
    try:
        controller.ensure_active(env.environment_id)
    except PermissionError:
        pass
    else:
        raise AssertionError("Stopped experiment must reject activity")

    restored = controller.reset(env.environment_id)
    assert restored.model_dump() == baseline
    assert controller.mark_reset(env.environment_id).state == "active"


def test_global_kill_switch_stops_all_experiments():
    controller = ExperimentController()
    first = generate_environment(seed=31)
    second = generate_environment(seed=32)
    controller.register(first)
    controller.register(second)
    controller.activate_global_kill_switch("test kill switch")
    assert controller.global_kill_switch is True
    assert controller.status(first.environment_id).state == "stopped"
    assert controller.status(second.environment_id).state == "stopped"
    try:
        controller.ensure_active(first.environment_id)
    except PermissionError:
        pass
    else:
        raise AssertionError("Global kill switch must block activity")
