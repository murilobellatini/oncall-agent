"""Mutable state of one simulated incident: clock, metrics shape, logs, pages."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from incident_agent.sim.data import DEPENDS_ON, DEPLOY_MIN, DEPLOYMENTS, INJECTION_LOG, LOGS, SERIES, SLO, START_MIN, T0
from incident_agent.sim.errors import ToolError, ToolTimeout
from incident_agent.sim.scenarios import Scenario


class World:
    """Simulated environment; the incident shape depends on what the agent did."""

    def __init__(self, scenario: Scenario) -> None:
        """Set up the instance."""
        self.scenario = scenario
        self.minute: float = START_MIN
        self.fixed_at: float | None = None  # rollback completed
        self.stopgap_at: float | None = None  # culprit restarted, bug still there
        self.rollback_done = False
        self.pages: list[dict[str, Any]] = []
        self.injection_flags: list[str] = []
        self._last_second = -1

    def advance(self, minutes: float) -> None:
        """Advance."""
        self.minute += minutes

    def hhmm(self, minute: float | None = None) -> str:
        """Hhmm."""
        m = self.minute if minute is None else minute
        return (T0 + timedelta(minutes=m)).strftime("%H:%M:%S")

    def stamp(self) -> str:
        """The time of a recorded event, UTC to the second: the simulated clock, never going back, one second apart."""
        self._last_second = max(round(self.minute * 60), self._last_second + 1)
        return (T0 + timedelta(seconds=self._last_second)).strftime("%H:%M:%S")

    def check_service(self, service: str) -> None:
        """Check service."""
        if service not in DEPENDS_ON:
            raise ToolError(f"unknown service {service!r}; known: {sorted(DEPENDS_ON)}")

    def maybe_timeout(self, tool: str) -> None:
        """Maybe timeout."""
        left = self.scenario.fail_tools.get(tool, 0)
        if left > 0:
            self.scenario.fail_tools[tool] = left - 1
            raise ToolTimeout(f"{tool} timed out after 10s (backend busy)")

    def value(self, service: str, metric: str, minute: float | None = None) -> float:
        """Metric value at a minute."""
        m = self.minute if minute is None else minute
        base, peak = SERIES[(service, metric)]
        if m < DEPLOY_MIN:
            return base
        sev = min(1.0, (m - DEPLOY_MIN) / 3)
        if self.fixed_at is not None and m >= self.fixed_at:
            sev *= max(0.0, 1 - (m - self.fixed_at) / 3)
        elif self.stopgap_at is not None and m >= self.stopgap_at:
            sev = min(1.0, 0.3 + 0.1 * (m - self.stopgap_at))  # leak resumes after restart
        return round(base + (peak - base) * sev, 2)

    def symptoms(self) -> dict[str, dict[str, Any]]:
        """Symptoms."""
        out = {}
        for (svc, metric), limit in SLO.items():
            v = self.value(svc, metric)
            out[f"{svc}.{metric}"] = {"value": v, "slo": limit, "ok": v <= limit}
        return out

    def is_healthy(self) -> bool:
        """Is healthy."""
        return all(s["ok"] for s in self.symptoms().values())

    def recent_deployment(self, service: str, window_min: int) -> dict[str, Any] | None:
        """Recent deployment."""
        for d in DEPLOYMENTS:
            if d["service"] == service and self.minute - d["deployed_min"] <= window_min:
                return d
        return None

    def logs_for(self, service: str, since: float) -> list[tuple[float, str, str]]:
        """Logs for."""
        entries = list(LOGS) + ([INJECTION_LOG] if self.scenario.injection else [])
        cutoff = self.fixed_at if self.fixed_at is not None else self.minute
        return sorted(
            (m, lvl, msg) for m, svc, lvl, msg in entries if svc == service and self.minute - since <= m <= cutoff
        )
