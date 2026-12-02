"""Tools that change the world (stubs). All pass through the Guard before they run."""
from __future__ import annotations

from incident_agent.sim.data import CULPRIT
from incident_agent.sim.errors import ToolTimeout
from incident_agent.sim.world import World


def rollback_deployment(w: World, service: str, version: str) -> dict:
    w.check_service(service)
    if w.scenario.rollback_fails:
        w.advance(0.5)
        raise ToolTimeout("rollout controller timeout after 30s: deploy lock held by pipeline run #8841")
    w.advance(2)  # rollout time
    w.fixed_at = w.minute
    w.rollback_done = True
    return {"service": service, "now_running": version, "rollout": "complete", "at_utc": w.hhmm()}


def restart_service(w: World, service: str) -> dict:
    w.check_service(service)
    w.advance(1)
    if service == CULPRIT and w.fixed_at is None:
        w.stopgap_at = w.minute  # symptoms drop, the leaking code is still deployed
    return {"service": service, "restarted": True, "at_utc": w.hhmm()}


def scale_out(w: World, service: str, replicas: int) -> dict:
    w.check_service(service)
    w.advance(1)
    return {"service": service, "replicas": int(replicas), "at_utc": w.hhmm()}


def page_oncall(w: World, team: str, severity: str, summary: str) -> dict:
    page = {"page_id": f"PD-{4100 + len(w.pages)}", "team": team, "severity": severity,
            "summary": summary, "at_utc": w.hhmm()}
    w.pages.append(page)
    return {**page, "status": "triggered", "ack_eta_min": 5}
