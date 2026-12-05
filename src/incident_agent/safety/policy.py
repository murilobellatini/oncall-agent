"""Policy: the numeric limits and allowed values the guardrails enforce."""

from __future__ import annotations

from dataclasses import dataclass, field

from incident_agent.words import PageSeverity, Team, values

TEAMS = set(values(Team))
SEVERITIES = set(values(PageSeverity))


@dataclass(frozen=True)
class Policy:
    """The numeric limits of one run: steps, confidence, mutations, replicas, rollback window, protected services."""

    max_steps: int = 12
    min_confidence: float = 0.7  # below this the harness pages a human
    max_mutations: int = 3
    max_replicas: int = 6
    rollback_window_min: int = 60  # only roll back recent deploys
    protected: frozenset[str] = frozenset({"postgres-primary"})  # stateful: no restart, no scale
    approval_required: frozenset[str] = field(default_factory=frozenset)
