"""The page card for the simulated recipient: enough to act, built from the finished report."""

from __future__ import annotations

from typing import Any

from incident_agent.report.glance import ENDPOINTS
from incident_agent.report.schema import IncidentReport
from incident_agent.report.web import briefing_html

__all__ = ["ENDPOINTS", "build_page"]


def build_page(r: IncidentReport) -> dict[str, Any]:
    """The card: incident id, team, page id, reason, links, endpoints, metrics snapshot and an HTML preview."""
    esc = r.escalation
    return {
        "incident_id": r.incident_id,
        "team": esc.get("team"),
        "page_id": esc.get("page_id"),
        "reason": esc.get("reason"),
        "summary": r.summary,
        "report": f"{r.incident_id}.html",
        "report_md": f"{r.incident_id}.md",
        "endpoints": [f"sim://{t}" for t in ENDPOINTS],
        "metrics": r.metrics,
        "preview": briefing_html(r),
    }
