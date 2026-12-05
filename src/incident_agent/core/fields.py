"""The report fields the harness writes after the loop: release facts, schema 3 fields and alert metrics."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from incident_agent.report import limits
from incident_agent.report.parts import Action, AlertMetric
from incident_agent.safety.severity import clamp_severity
from incident_agent.sim.data import DETECTION_MIN, SLO, T0
from incident_agent.sim.world import World
from incident_agent.words import Priority, RootCategory


def hhmm(minute: float) -> str:
    """A minute of the simulated day as HH:MM:SS UTC."""
    return (T0 + timedelta(minutes=minute)).strftime("%H:%M:%S")


def root_cause(a: dict[str, Any], world: World) -> dict[str, Any]:
    """The model's root cause plus the release the harness knows for the culprit (version, deploy time)."""
    rc = dict(a.get("root_cause") or {})
    if not rc:
        rc = {
            "description": "undetermined",
            "category": RootCategory.UNKNOWN.value,
            "confidence": 0.0,
            "culprit_service": world.culprit,
        }
    release = next((d for d in world.deployments if d.service == rc.get("culprit_service")), None)
    if release and release.deployed_min >= 0:
        rc["version"], rc["deployed_at"] = release.version, hhmm(release.deployed_min)[:5]
    return rc


def schema3(
    a: dict[str, Any], status: str, paged: bool, world: World, actions: list[Action], forced: bool
) -> dict[str, str]:
    """The schema 3 fields: severity clamped, do-now filled, why-human, next update and blocker by the harness."""
    failed = [x for x in actions if x.failed]
    alerting = sum(1 for s in world.symptoms().values() if not s["ok"])
    mitigated = any(x.verified_healthy for x in actions)
    p1 = next((f["item"] for f in a.get("follow_ups", []) if f.get("priority") == Priority.P1), "")
    why = a.get("why_human") or ""
    if paged and not why:
        why = "The alerts are not verifiably back within limits." if forced else "The agent chose to hand over."
    last = failed[-1] if failed else None
    return {
        "severity": clamp_severity(str(a.get("severity") or ""), status, alerting >= 2 and not mitigated),
        "do_now": str(a.get("do_now") or p1)[: limits.DO_NOW],
        "why_human": why[: limits.WHY_HUMAN] if paged else "",
        "next_update": hhmm(DETECTION_MIN + 30)[:5] if paged else "",
        "blocker": f"{last.action}: {last.outcome.removeprefix('failed: ')}" if last else "",
    }


def metrics(world: World) -> list[AlertMetric]:
    """The alert metrics from the sim: baseline, peak, SLO and the value now (after the last action)."""
    return [
        AlertMetric(
            service=svc,
            metric=metric,
            baseline=world.series[(svc, metric)][0],
            peak=world.series[(svc, metric)][1],
            slo=limit,
            after=world.value(svc, metric),
        )
        for (svc, metric), limit in SLO.items()
    ]
