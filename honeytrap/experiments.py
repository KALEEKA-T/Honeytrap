"""Experiment lifecycle, deterministic scenario runner, and kill switch."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone

from honeytrap.schemas import EnvironmentManifest, ExperimentStatus, InteractionEvent


class ExperimentController:
    def __init__(self) -> None:
        self._baselines: dict[str, EnvironmentManifest] = {}
        self._states: dict[str, ExperimentStatus] = {}
        self._global_kill_switch = False

    @property
    def global_kill_switch(self) -> bool:
        return self._global_kill_switch

    def register(self, environment: EnvironmentManifest) -> None:
        self._baselines[environment.environment_id] = deepcopy(environment)
        self._states[environment.environment_id] = ExperimentStatus(
            environment_id=environment.environment_id, state="active"
        )

    def status(self, environment_id: str) -> ExperimentStatus:
        if environment_id not in self._states:
            raise KeyError("Experiment not found.")
        return self._states[environment_id].model_copy(deep=True)

    def ensure_active(self, environment_id: str) -> None:
        status = self.status(environment_id)
        if self._global_kill_switch or status.state != "active":
            raise PermissionError("Experiment is stopped by lifecycle control.")

    def record_event(self, environment_id: str, event_count: int) -> None:
        self.ensure_active(environment_id)
        self._states[environment_id] = self._states[environment_id].model_copy(
            update={"event_count": event_count, "updated_at": datetime.now(timezone.utc)}
        )

    def stop(self, environment_id: str, reason: str = "operator_stop") -> ExperimentStatus:
        current = self.status(environment_id)
        stopped = current.model_copy(
            update={
                "state": "stopped",
                "stop_reason": reason[:160],
                "updated_at": datetime.now(timezone.utc),
            }
        )
        self._states[environment_id] = stopped
        return stopped.model_copy(deep=True)

    def activate_global_kill_switch(self, reason: str = "global_kill_switch") -> None:
        self._global_kill_switch = True
        for environment_id in list(self._states):
            self.stop(environment_id, reason)

    def reset(self, environment_id: str) -> EnvironmentManifest:
        if self._global_kill_switch:
            raise PermissionError("Release the global kill switch before resetting an experiment.")
        baseline = self._baselines.get(environment_id)
        if baseline is None:
            raise KeyError("Experiment not found.")
        return deepcopy(baseline)

    def mark_reset(self, environment_id: str) -> ExperimentStatus:
        if environment_id not in self._states:
            raise KeyError("Experiment not found.")
        self._states[environment_id] = ExperimentStatus(
            environment_id=environment_id, state="active"
        )
        return self.status(environment_id)

    def release_global_kill_switch(self) -> None:
        """Release the process-local switch; environments still require reset."""
        self._global_kill_switch = False


def build_scenario_events(environment: EnvironmentManifest) -> list[InteractionEvent]:
    """Create a deterministic benign interaction trace over generated lab assets."""
    event_types = [
        "service_discovery",
        "authentication_probe",
        "resource_exploration",
        "data_access_attempt",
    ]
    events: list[InteractionEvent] = []
    for index, event_type in enumerate(event_types):
        asset = environment.assets[min(index, len(environment.assets) - 1)]
        events.append(
            InteractionEvent(
                event_id=f"scenario-{environment.seed}-{index + 1:03d}",
                environment_id=environment.environment_id,
                target_asset_id=asset.asset_id,
                event_type=event_type,
                source="built-in-benign-scenario",
                observed_at=datetime(2027, 1, 1, tzinfo=timezone.utc)
                + timedelta(seconds=index),
                details={"synthetic": True, "scenario": "enterprise-discovery-v1"},
            )
        )
    return events
