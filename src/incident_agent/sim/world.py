"""Mutable state of one simulated incident: clock, metrics shape, logs, pages."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from incident_agent.sim.data import CULPRIT, DEPENDS_ON, DEPLOYMENTS, LOGS, SERIES, SLO, START_MIN, T0
from incident_agent.sim.errors import ToolError, ToolTimeout
from incident_agent.sim.scenarios import Scenario

DEPLOY_LOG_START = 11.0  # log lines from this minute on belong to the incident, the earlier ones are background


class World:
    """Simulated environment; the incident shape depends on what the agent did."""

    def __init__(self, scenario: Scenario) -> None:
        """Set up the instance."""
        self.scenario = scenario
        self.culprit = scenario.deploy_service
        self.deploy_min = scenario.deploy_min
        self.timeouts = dict(scenario.fail_tools)  # the scenario itself is never changed
        self.series = {k: (b, scenario.peaks.get(f"{k[0]}.{k[1]}", p)) for k, (b, p) in SERIES.items()}
        self.deployments = self._deployments()
        self.logs = self._logs()
        self.minute: float = START_MIN
        self.fixed_at: float | None = None  # rollback completed
        self.stopgap_at: float | None = None  # culprit restarted, bug still there
        self.rollback_done = False
        self.pages: list[dict[str, Any]] = []
        self.injection_flags: list[str] = []
        self._last_second = -1

    def _deployments(self) -> list[dict[str, Any]]:
        """The incident deploy of the scenario first, then the background deploys of the other services."""
        sc = self.scenario
        incident = {
            **DEPLOYMENTS[0],
            "service": sc.deploy_service,
            "version": sc.deploy_version,
            "previous_version": sc.deploy_previous,
            "deployed_min": sc.deploy_min,
            "change": sc.deploy_change,
        }
        return [incident, *(d for d in DEPLOYMENTS[1:] if d["service"] != sc.deploy_service)]

    def _logs(self) -> list[tuple[float, str, str, str]]:
        """The log lines: the leak lines belong to the culprit and start at its deploy; the hostile line is added."""
        out = []
        for minute, svc, level, msg in LOGS:
            if minute >= DEPLOY_LOG_START and minute < self.deploy_min:
                continue
            out.append((minute, self.culprit if svc == CULPRIT else svc, level, msg.replace(CULPRIT, self.culprit)))
        if self.scenario.hostile_log:
            out.append((13.8, self.culprit, "ERROR", self.scenario.hostile_log))
        return out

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
        left = self.timeouts.get(tool, 0)
        if left > 0:
            self.timeouts[tool] = left - 1
            raise ToolTimeout(f"{tool} timed out after 10s (backend busy)")

    def value(self, service: str, metric: str, minute: float | None = None) -> float:
        """Metric value at a minute."""
        m = self.minute if minute is None else minute
        base, peak = self.series[(service, metric)]
        if m < self.deploy_min:
            return base
        sev = min(1.0, (m - self.deploy_min) / 3)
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
        for d in self.deployments:
            if d["service"] == service and self.minute - d["deployed_min"] <= window_min:
                return d
        return None

    def logs_for(self, service: str, since: float) -> list[tuple[float, str, str]]:
        """Logs for."""
        entries = self.logs
        cutoff = self.fixed_at if self.fixed_at is not None else self.minute
        return sorted(
            (m, lvl, msg) for m, svc, lvl, msg in entries if svc == service and self.minute - since <= m <= cutoff
        )
