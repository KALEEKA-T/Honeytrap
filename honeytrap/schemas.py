"""Typed domain models for synthetic environments and experiments."""

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class Asset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str
    name: str
    asset_type: Literal["host", "service", "identity", "document", "api"]
    zone: Literal["lab"]
    decoy: bool = True
    enabled: bool = True
    attributes: dict[str, Any] = Field(default_factory=dict)


class TopologyLink(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_asset_id: str
    target_asset_id: str
    relationship: Literal["hosts", "authenticates_to", "exposes", "stores", "accesses"]


class EnvironmentManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    environment_id: str
    seed: int
    assets: list[Asset]
    links: list[TopologyLink] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class InteractionEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str
    environment_id: str
    source: str = "scenario-driver"
    target_asset_id: str
    event_type: Literal[
        "service_discovery", "authentication_probe", "credential_interaction",
        "resource_exploration", "data_access_attempt"
    ]
    observed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    details: dict[str, Any] = Field(default_factory=dict)


class BehaviourAssessment(BaseModel):
    stage: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_event_ids: list[str]


class ActionProposal(BaseModel):
    action_id: str
    environment_id: str
    target_asset_id: str
    action_type: Literal[
        "enable_decoy", "change_simulated_banner", "present_synthetic_resource",
        "increase_instrumentation", "reset_environment"
    ]
    parameters: dict[str, Any] = Field(default_factory=dict)
    rationale: str


class SafetyDecision(BaseModel):
    action_id: str
    allowed: bool
    reason: str


class ExperimentStatus(BaseModel):
    environment_id: str
    state: Literal["active", "stopped"]
    stop_reason: str | None = None
    event_count: int = 0
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
