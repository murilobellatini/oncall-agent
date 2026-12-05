"""Scenario definitions: variations of the same incident, read from `scenarios/*.json`."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field

from incident_agent.sim.data import CULPRIT, DEPLOY_MIN

DEFAULT_CHANGE = "feature-store batching + async scoring path"


@dataclass
class Scenario:
    """One incident: the deploy that breaks things, the peaks, the failing tools and the hostile log line."""

    name: str
    description: str
    rollback_fails: bool = False
    hostile_log: str | None = None
    fail_tools: dict[str, int] = field(default_factory=dict)  # read tool -> timeouts at the start
    deploy_service: str = CULPRIT
    deploy_version: str = "v2.3.1"
    deploy_previous: str = "v2.3.0"
    deploy_min: int = DEPLOY_MIN
    deploy_change: str = DEFAULT_CHANGE
    peaks: dict[str, float] = field(default_factory=dict)  # "service.metric" -> peak; empty keeps the story's peaks


_CUSTOM: dict[str, Scenario] = {}


def register(scenario: Scenario) -> None:
    """Make a scenario from a file known to `scenarios()` for this process (a file wins over a default of its name)."""
    _CUSTOM[scenario.name] = scenario


def default_scenarios() -> dict[str, Scenario]:
    """The scenarios of the `scenarios/` folder, fresh each call."""
    from incident_agent.sim.scenario_file import default_files, load_file

    return {p.stem: load_file(p) for p in default_files()}


def scenarios() -> dict[str, Scenario]:
    """Fresh copies: the default files, then the files registered by `--scenario-file`."""
    return {**default_scenarios(), **copy.deepcopy(_CUSTOM)}
