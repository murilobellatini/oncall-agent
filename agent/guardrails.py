"""Guardrails enforced in code, outside the model: a prompt is a request, this is a wall."""
from __future__ import annotations

from dataclasses import dataclass, field

from .tools import MUTATING, TOOLS
from .world import DEPENDS_ON, World

TEAMS = {"platform-oncall", "payments-oncall", "dba-oncall", "fraud-oncall"}
SEVERITIES = {"critical", "high", "medium", "low"}


@dataclass(frozen=True)
class Policy:
    max_steps: int = 12
    min_confidence: float = 0.7  # below this the harness pages a human
    max_mutations: int = 3
    max_replicas: int = 6
    rollback_window_min: int = 60  # only roll back recent deploys
    protected: frozenset[str] = frozenset({"postgres-primary"})  # stateful: no restart, no scale
    approval_required: frozenset[str] = field(default_factory=frozenset)


class Guard:
    """Returns a denial reason for a proposed call, or None if allowed."""

    def __init__(self, policy: Policy, world: World) -> None:
        self.policy, self.world = policy, world
        self.mutations = 0
        self.rollback_attempted: set[str] = set()

    def check(self, name: str, args: dict) -> str | None:
        if name not in TOOLS:
            return f"tool {name!r} is not on the allowlist"
        if name in MUTATING and self.mutations >= self.policy.max_mutations:
            return f"mutation budget ({self.policy.max_mutations}) used up; page a human"
        checker = getattr(self, f"_check_{name}", None)
        return checker(args) if checker else None

    def note_attempt(self, name: str, args: dict) -> None:
        if name in MUTATING:
            self.mutations += 1
        if name == "rollback_deployment":
            self.rollback_attempted.add(args.get("service", ""))

    def _check_rollback_deployment(self, a: dict) -> str | None:
        dep = self.world.recent_deployment(a.get("service", ""), self.policy.rollback_window_min)
        if dep is None:
            return f"no deployment of {a.get('service')} in the last {self.policy.rollback_window_min} min"
        if a.get("version") != dep["previous_version"]:
            return f"can only roll back to the previous known-good version {dep['previous_version']}"
        return None

    def _check_restart_service(self, a: dict) -> str | None:
        svc = a.get("service", "")
        if svc in self.policy.protected:
            return f"{svc} is protected (stateful); restart is never autonomous"
        if self.world.recent_deployment(svc, self.policy.rollback_window_min) and svc not in self.rollback_attempted:
            return f"{svc} was deployed recently: rollback is preferred, attempt it first"
        return None

    def _check_scale_out(self, a: dict) -> str | None:
        svc = a.get("service", "")
        try:
            replicas = int(a.get("replicas", 0))
        except (TypeError, ValueError):
            return "replicas must be an integer"
        if svc in self.policy.protected:
            return f"{svc} is protected (stateful); cannot scale out"
        if not 1 <= replicas <= self.policy.max_replicas:
            return f"replicas must be between 1 and {self.policy.max_replicas}"
        pool = self.world.value("postgres-primary", "connection_pool_used_pct")
        if "postgres-primary" in DEPENDS_ON.get(svc, []) and pool >= 90:
            return f"scaling {svc} adds DB connections while the pool is at {pool}%"
        return None

    def _check_page_oncall(self, a: dict) -> str | None:
        if a.get("team") not in TEAMS:
            return f"unknown team; valid: {sorted(TEAMS)}"
        if a.get("severity") not in SEVERITIES:
            return f"unknown severity; valid: {sorted(SEVERITIES)}"
        return None
