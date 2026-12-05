"""The small parts of a report the harness writes, as dataclasses; `to_dict` gives the saved JSON form."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from incident_agent.words import Priority


@dataclass
class Event:
    """One line of the timeline: when and what."""

    time: str
    event: str

    def to_dict(self) -> dict[str, Any]:
        """The JSON form of the event."""
        return asdict(self)


@dataclass
class Action:
    """One action the agent took (or tried): the tool, its arguments, the outcome and the verified health."""

    time: str
    action: str
    args: dict[str, Any]
    outcome: str
    verified_healthy: bool | None

    @property
    def failed(self) -> bool:
        """True when the outcome says the action failed."""
        return self.outcome.startswith("failed")

    def to_dict(self) -> dict[str, Any]:
        """The JSON form of the action."""
        return asdict(self)


@dataclass
class FollowUp:
    """One thing to do after the incident, with its owner and priority."""

    item: str
    owner: str
    priority: Priority

    def to_dict(self) -> dict[str, str]:
        """The JSON form of the follow-up, the priority as its plain string."""
        return {"item": self.item, "owner": self.owner, "priority": str(self.priority)}


@dataclass
class AlertMetric:
    """One alert metric: its baseline, peak, SLO limit and the value after the last action."""

    service: str
    metric: str
    baseline: float
    peak: float
    slo: float
    after: float

    def to_dict(self) -> dict[str, Any]:
        """The JSON form of the metric."""
        return asdict(self)
