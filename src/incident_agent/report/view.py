"""What a report page says, as plain data: one place, so the HTML and the Markdown agree."""

from __future__ import annotations

from typing import Any

from incident_agent.report import palette
from incident_agent.report.schema import IncidentReport
from incident_agent.report.steps import CATEGORIES, TYPES


def briefing(r: IncidentReport) -> dict[str, str]:
    """The top of the page: status, culprit, category, confidence and summary, all from the report fields."""
    rc = r.root_cause
    paged = r.escalation.get("paged")
    return {
        "incident_id": r.incident_id,
        "status": r.status,
        "meaning": "success" if r.status == "RESOLVED" else "failure",
        "culprit": str(rc.get("culprit_service")),
        "headline": f"{str(rc.get('category')).replace('_', ' ').capitalize()} in {rc.get('culprit_service')}",
        "category": str(rc.get("category")),
        "confidence": f"{float(rc.get('confidence') or 0):.2f}",
        "summary": r.summary,
        "paged": f"{r.escalation.get('team')} ({r.escalation.get('page_id')})" if paged else "",
    }


def metric_rows(r: IncidentReport) -> list[dict[str, Any]]:
    """One row per alert metric; `over` when the value after the action is above its SLO."""
    return [
        {"name": f"{m['service']} {m['metric']}", **{k: m[k] for k in ("baseline", "peak", "slo", "after")}}
        | {"over": m["after"] > m["slo"]}
        for m in r.metrics
    ]


def _args(args: dict[str, Any]) -> str:
    """Arguments as `k=v` pairs."""
    return ", ".join(f"{k}={v}" for k, v in args.items())


def _verification(r: IncidentReport) -> list[str]:
    """What was checked after acting: the final health check and each verified action."""
    final = r.meta.get("final_health_check")
    out = [] if final is None else [f"final health check: {'healthy' if final else 'not healthy'}"]
    out += [
        f"{a['action']}: {'healthy' if a['verified_healthy'] else 'not healthy'}"
        for a in r.actions
        if a.get("verified_healthy") is not None
    ]
    return out


def bullets(r: IncidentReport) -> list[tuple[str, list[str]]]:
    """The second level: five titled lists, each straight from its report field ("none" when empty)."""
    parts = [
        ("Action taken", [f"{a['time']} {a['action']}({_args(a['args'])}) -> {a['outcome']}" for a in r.actions]),
        ("Verification", _verification(r)),
        ("Ruled out", [f"{x.get('hypothesis')}: {x.get('why')}" for x in r.ruled_out]),
        ("Residual risk", [str(x) for x in r.residual_risk]),
        ("Follow-ups", [f"[{f.get('priority')}] {f.get('item')} (owner: {f.get('owner')})" for f in r.follow_ups]),
    ]
    return [(title, items or ["none"]) for title, items in parts]


def step_rows(r: IncidentReport) -> list[dict[str, str]]:
    """The third level: one row per typed step, with its colour meaning."""
    return [
        {
            "n": str(s["n"]),
            "type": TYPES[s["type"]],
            "category": CATEGORIES[s["category"]],
            "text": s["text"],
            "meaning": palette.step_meaning(s),
        }
        for s in r.steps
    ]
