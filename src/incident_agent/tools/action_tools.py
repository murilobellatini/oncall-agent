"""Tools that change the world (stubs). All pass through the Guard before they run."""

from __future__ import annotations

from typing import Any

from incident_agent.sim.errors import ToolTimeout
from incident_agent.sim.world import Page, World


def rollback_deployment(w: World, service: str, version: str) -> dict[str, Any]:
    """Returns {"success": bool}; failures raise ToolError with the reason."""
    w.check_service(service)
    if w.scenario.rollback_fails:
        w.advance(0.5)
        raise ToolTimeout("rollout controller timeout after 30s: deploy lock held by pipeline run #8841")
    w.advance(2)  # rollout time
    w.fixed_at = w.minute
    w.rollback_done = True
    return {"success": True}


def restart_service(w: World, service: str) -> dict[str, Any]:
    """Restart a service; the culprit's symptoms drop for a while but the bug stays."""
    w.check_service(service)
    w.advance(1)
    if service == w.culprit and w.fixed_at is None:
        w.stopgap_at = w.minute  # symptoms drop, the leaking code is still deployed
    return {"success": True}


def scale_out(w: World, service: str, replicas: int) -> dict[str, Any]:
    """Add replicas of a service (a stub: only the clock moves)."""
    w.check_service(service)
    w.advance(1)
    return {"success": True}


def page_oncall(w: World, team: str, severity: str, summary: str) -> None:
    """Pages a human. Returns None (as in the assignment); the page is recorded on the world."""
    w.pages.append(
        Page(
            page_id=f"PD-{4100 + len(w.pages)}",
            team=team,
            severity=severity,
            summary=summary,
            at_utc=w.hhmm(),
        )
    )
