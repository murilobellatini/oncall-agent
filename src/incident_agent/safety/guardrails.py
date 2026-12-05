"""Guardrails enforced in code, outside the model: a prompt is a request, this is a wall."""

from __future__ import annotations

from typing import Any

from incident_agent.safety.policy import SEVERITIES, TEAMS, Policy
from incident_agent.sim.data import DEPENDS_ON
from incident_agent.sim.world import World
from incident_agent.tools.registry import MUTATING, TOOLS


class Guard:
    """Returns a denial reason for a proposed call, or None if allowed."""

    def __init__(self, policy: Policy, world: World) -> None:
        """Set up the instance."""
        self.policy, self.world = policy, world
        self.mutations = 0
        self.step = 0  # set by the agent loop before each check
        self.rollback_attempted: set[str] = set()

    def check(self, name: str, args: dict[str, Any]) -> str | None:
        """Check the tool name and the mutation budget, then the check of that tool; None when allowed."""
        if name not in TOOLS:
            return f"tool {name!r} is not on the allowlist"
        if name in MUTATING and self.mutations >= self.policy.max_mutations:
            return f"mutation budget ({self.policy.max_mutations}) used up; page a human"
        checker = getattr(self, f"_check_{name}", None)
        return checker(args) if checker else None

    def allowed_because(self, name: str) -> str:
        """Short reason a guarded call passed, for the log."""
        return {
            "rollback_deployment": "inside the rollback window, to the previous known-good version",
            "restart_service": "not protected, and no recent deploy or rollback already tried",
            "scale_out": "within the replica limit, database pool not saturated",
            "page_oncall": "valid team and severity, a safe fix was tried first",
        }.get(name, "passed every check")

    def note_attempt(self, name: str, args: dict[str, Any]) -> None:
        """Count a mutation and remember which service a rollback was tried on."""
        if name in MUTATING:
            self.mutations += 1
        if name == "rollback_deployment":
            self.rollback_attempted.add(args.get("service", ""))

    def _check_rollback_deployment(self, a: dict[str, Any]) -> str | None:
        """Allow a rollback only to the previous version of a recent deploy."""
        dep = self.world.recent_deployment(a.get("service", ""), self.policy.rollback_window_min)
        if dep is None:
            return f"no deployment of {a.get('service')} in the last {self.policy.rollback_window_min} min"
        if a.get("version") != dep.previous_version:
            return f"can only roll back to the previous known-good version {dep.previous_version}"
        return None

    def _check_restart_service(self, a: dict[str, Any]) -> str | None:
        """Refuse to restart a protected service, or one with a recent deploy not yet rolled back."""
        svc = a.get("service", "")
        if svc in self.policy.protected:
            return f"{svc} is protected (stateful); restart is never autonomous"
        if self.world.recent_deployment(svc, self.policy.rollback_window_min) and svc not in self.rollback_attempted:
            return f"{svc} was deployed recently: rollback is preferred, attempt it first"
        return None

    def _check_scale_out(self, a: dict[str, Any]) -> str | None:
        """Limit replicas, protect stateful services and keep scaling from saturating the database."""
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

    def _check_page_oncall(self, a: dict[str, Any]) -> str | None:
        """Require a known team and severity, and a safe fix tried first."""
        if a.get("team") not in TEAMS:
            return f"unknown team; valid: {sorted(TEAMS)}"
        if a.get("severity") not in SEVERITIES:
            return f"unknown severity; valid: {sorted(SEVERITIES)}"
        if self.mutations == 0 and self.step < self.policy.max_steps - 1:
            return "paging is for incidents you could not resolve: attempt a safe fix first"
        return None
