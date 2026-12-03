"""The page card for the simulated recipient: enough to act, built from the finished report."""

from __future__ import annotations

from typing import Any

from incident_agent.report.schema import IncidentReport
from incident_agent.report.web import briefing_html

# simulated read endpoints the paged person can open (the sim read tools; no real system exists)
ENDPOINTS = ("get_error_logs", "get_metrics_history", "get_recent_deployments")


def build_page(r: IncidentReport) -> dict[str, Any]:
    """The card: incident id, team, page id, reason, links, endpoints, metrics snapshot and an HTML preview."""
    esc = r.escalation
    return {
        "incident_id": r.incident_id,
        "team": esc.get("team"),
        "page_id": esc.get("page_id"),
        "reason": esc.get("reason"),
        "report": f"{r.incident_id}.html",
        "report_md": f"{r.incident_id}.md",
        "endpoints": [f"sim://{t}" for t in ENDPOINTS],
        "metrics": r.metrics,
        "preview": briefing_html(r),
    }
