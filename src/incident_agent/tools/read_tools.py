"""Read-only investigation tools (stubs over the simulated World)."""

from __future__ import annotations

from typing import Any

from incident_agent.safety.injection import flag
from incident_agent.sim.data import DEPENDS_ON
from incident_agent.sim.errors import ToolError
from incident_agent.sim.world import World

RUNBOOKS = {
    "bad_deploy": "1) Correlate alert start with deployments in the last 60 min. 2) If correlated and the previous "
    "version is known-good, roll back. 3) Verify symptom metrics. Restart is NOT a substitute.",
    "memory_leak": "Restart only relieves the leak temporarily. Prefer rollback if a recent deploy caused it. "
    "If the leak returns after restart, page the owning team.",
    "connection_pool_exhaustion": "1) Find the client holding connections (pg_stat_activity by app). 2) If it is a "
    "recent deploy, roll it back. 3) Never scale out DB clients or restart the primary. "
    "4) Verify pool_used_pct < 70% for 5 min. 5) Page dba-oncall if no recovery in 10 min.",
    "latency_regression": "Check downstream dependencies first, then recent deploys, then traffic. "
    "Scaling out helps only if CPU-bound.",
}


def get_service_dependencies(w: World, service: str) -> list[str]:
    """Dependency edges touching the service, both directions, as 'A depends on B'."""
    w.maybe_timeout("get_service_dependencies")
    w.check_service(service)
    return [f"{s} depends on {d}" for s, deps in DEPENDS_ON.items() for d in deps if service in (s, d)] or [
        f"{service} has no dependencies"
    ]


def get_recent_deployments(w: World, since_minutes: int) -> list[dict[str, Any]]:
    """The deployments inside the last `since_minutes`, plus the rollback event once one was done."""
    w.maybe_timeout("get_recent_deployments")
    rows = [d for d in w.deployments if w.minute - d.deployed_min <= since_minutes]
    out = [
        {
            "service": d.service,
            "version": d.version,
            "previous_version": d.previous_version,
            "deployed_at_utc": w.hhmm(d.deployed_min)
            if d.deployed_min >= 0
            else f"{abs(d.deployed_min)} min before 03:00",
            "author": d.author,
            "change": d.change,
        }
        for d in rows
    ]
    if w.rollback_done:
        out.append(
            {
                "service": w.culprit,
                "version": w.scenario.deploy_previous,
                "event": "rollback",
                "deployed_at_utc": w.hhmm(),
            }
        )
    return out


def get_error_logs(w: World, service: str, since_minutes: int) -> list[str]:
    """The WARN, ERROR and FATAL lines of a service for the last `since_minutes`."""
    w.maybe_timeout("get_error_logs")
    w.check_service(service)
    lines = [
        f"{w.hhmm(minute)} {level} {service}: {flag(w, service, msg)}"
        for minute, level, msg in w.logs_for(service, since_minutes)
    ]
    return lines or [f"no WARN/ERROR lines for {service} in the last {since_minutes} min"]


def get_metrics_history(w: World, service: str, metric: str, since_minutes: int) -> dict[str, Any]:
    """A metric of a service as (time, value) points every 2 minutes."""
    w.maybe_timeout("get_metrics_history")
    w.check_service(service)
    if (service, metric) not in w.series:
        avail = sorted(m for s, m in w.series if s == service)
        raise ToolError(f"no metric {metric!r} for {service}; available: {avail}")
    since = min(max(int(since_minutes), 2), 120)
    points = []
    t = w.minute - since
    while t <= w.minute + 1e-9:
        points.append({"t": w.hhmm(t)[:5], "v": w.value(service, metric, t)})
        t += 2
    return {"service": service, "metric": metric, "points": points}


def get_runbook(w: World, issue_type: str) -> str:
    """The runbook text for an issue type, or a message listing the available ones."""
    w.maybe_timeout("get_runbook")
    if issue_type not in RUNBOOKS:
        return f"no runbook for {issue_type!r}; available: {sorted(RUNBOOKS)}"
    return RUNBOOKS[issue_type]
