"""Mutable state of one simulated incident: clock, metrics shape, logs, pages."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import timedelta
from typing import Any

from incident_agent.sim.data import (
    CULPRIT,
    DEPENDS_ON,
    DEPLOYMENTS,
    LOGS,
    SERIES,
    SLO,
    START_MIN,
    T0,
    Deployment,
    LogLine,
)
from incident_agent.sim.errors import ToolError, ToolTimeout
from incident_agent.sim.scenarios import Scenario
from incident_agent.words import Level

DEPLOY_LOG_START = 11.0  # log lines from this minute on belong to the incident, the earlier ones are background


@dataclass
class Page:
    """One page to a human on-call team, recorded on the world."""

    page_id: str
    team: str
    severity: str
    summary: str
    at_utc: str


class World:
    """Simulated environment; the incident shape depends on what the agent did."""

    def __init__(self, scenario: Scenario) -> None:
        """Set up the world of one scenario: its deploys, logs, metric peaks and an empty page list."""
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
        self.pages: list[Page] = []
        self.injection_flags: list[str] = []
        self._last_second = -1

    def _deployments(self) -> list[Deployment]:
        """The incident deploy of the scenario first, then the background deploys of the other services."""
        sc = self.scenario
        incident = replace(
            DEPLOYMENTS[0],
            service=sc.deploy_service,
            version=sc.deploy_version,
            previous_version=sc.deploy_previous,
            deployed_min=sc.deploy_min,
            change=sc.deploy_change,
        )
        return [incident, *(d for d in DEPLOYMENTS[1:] if d.service != sc.deploy_service)]

    def _logs(self) -> list[LogLine]:
        """The log lines: the leak lines belong to the culprit and start at its deploy; the hostile line is added."""
        out = []
        for line in LOGS:
            if line.minute >= DEPLOY_LOG_START and line.minute < self.deploy_min:
                continue
            svc = self.culprit if line.service == CULPRIT else line.service
            out.append(replace(line, service=svc, message=line.message.replace(CULPRIT, self.culprit)))
        if self.scenario.hostile_log:
            out.append(LogLine(13.8, self.culprit, Level.ERROR, self.scenario.hostile_log))
        return out

    def advance(self, minutes: float) -> None:
        """Move the simulated clock forward."""
        self.minute += minutes

    def hhmm(self, minute: float | None = None) -> str:
        """A minute of the simulated day (default: now) as HH:MM:SS UTC."""
        m = self.minute if minute is None else minute
        return (T0 + timedelta(minutes=m)).strftime("%H:%M:%S")

    def stamp(self) -> str:
        """The time of a recorded event, UTC to the second: the simulated clock, never going back, one second apart."""
        self._last_second = max(round(self.minute * 60), self._last_second + 1)
        return (T0 + timedelta(seconds=self._last_second)).strftime("%H:%M:%S")

    def check_service(self, service: str) -> None:
        """Raise ToolError for a service the world does not know."""
        if service not in DEPENDS_ON:
            raise ToolError(f"unknown service {service!r}; known: {sorted(DEPENDS_ON)}")

    def maybe_timeout(self, tool: str) -> None:
        """Raise ToolTimeout while the scenario still has timeouts left for this tool."""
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
        """The alert metrics now: value, SLO limit and whether it is inside the limit."""
        out = {}
        for (svc, metric), limit in SLO.items():
            v = self.value(svc, metric)
            out[f"{svc}.{metric}"] = {"value": v, "slo": limit, "ok": v <= limit}
        return out

    def is_healthy(self) -> bool:
        """True when every alert metric is inside its SLO."""
        return all(s["ok"] for s in self.symptoms().values())

    def recent_deployment(self, service: str, window_min: int) -> Deployment | None:
        """The deployment of a service inside the window, or None."""
        for d in self.deployments:
            if d.service == service and self.minute - d.deployed_min <= window_min:
                return d
        return None

    def logs_for(self, service: str, since: float) -> list[tuple[float, str, str]]:
        """The (minute, level, message) lines of a service from `since` minutes ago up to the fix or now."""
        cutoff = self.fixed_at if self.fixed_at is not None else self.minute
        return sorted(
            (x.minute, x.level.value, x.message)
            for x in self.logs
            if x.service == service and self.minute - since <= x.minute <= cutoff
        )
