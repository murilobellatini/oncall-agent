"""What the first screen of a report says, as plain data derived from the run: no sample text lives here."""

from __future__ import annotations

import re
from typing import Any

from incident_agent.report.schema import IncidentReport

# simulated read endpoints the paged person can open (the sim read tools; no real system exists)
ENDPOINTS = ("get_error_logs", "get_metrics_history", "get_recent_deployments")
UNITS = {"ms": " ms", "pct": "%", "rps": " rps"}
# the first group of words found in a follow-up picks the sim read tool that helps most to act on it
TOPICS = (
    ("get_recent_deployments", ("deploy", "release", "pipeline", "lock", "rollback", "version")),
    ("get_metrics_history", ("latency", "metric", "health", "slo", "memory", "pool", "cpu", "rate")),
)
DEFAULT_TOOL = "get_error_logs"


def words(name: str) -> str:
    """`get_recent_deployments` to `recent deployments`: plain words for a tool, action or metric name."""
    return re.sub(r"^get_", "", name).replace("_", " ")


def link(tool: str) -> dict[str, str]:
    """A button for a sim read tool: label and `sim://` target."""
    return {"label": words(tool).capitalize(), "href": f"sim://{tool}"}


def tool_for(text: str) -> str:
    """The read tool that best fits a follow-up text."""
    low = text.lower()
    return next((tool for tool, keys in TOPICS if any(k in low for k in keys)), DEFAULT_TOOL)


def unit(metric: str) -> str:
    """The unit a metric name ends with."""
    return UNITS.get(metric.rsplit("_", 1)[-1], "")


def metric_label(m: dict[str, Any]) -> str:
    """`payment-service p99 latency`: service and metric, without the unit suffix."""
    base = m["metric"].rsplit("_", 1)[0] if unit(m["metric"]) else m["metric"]
    return f"{m['service']} {words(base)}"


def bars(r: IncidentReport) -> list[dict[str, Any]]:
    """One bar per alert metric: peak and limit as percent of the larger, and where it is now."""
    out = []
    for m in r.metrics:
        scale = max(m["peak"], m["slo"]) or 1
        out.append(
            {
                "label": metric_label(m),
                "peak": f"{m['peak']}{unit(m['metric'])}",
                "now": f"{m['after']}{unit(m['metric'])}",
                "limit": f"{m['slo']}{unit(m['metric'])}",
                "fill": round(100 * m["peak"] / scale, 1),
                "lim": round(100 * m["slo"] / scale, 1),
                "at": round(min(100.0, 100 * m["after"] / scale), 1),
                "peak_meaning": "failure" if m["peak"] > m["slo"] else "success",
                "now_meaning": "failure" if m["after"] > m["slo"] else "success",
            }
        )
    return out


def _done(outcome: str) -> str:
    """The meaning of an action outcome: failed is red, a verified-unhealthy success is checked elsewhere."""
    return "failure" if outcome.startswith("failed") else "success"


def did(r: IncidentReport) -> list[dict[str, str]]:
    """The agent's actions as chips: one per distinct action and result, with a count when repeated."""
    seen: dict[tuple[str, str], int] = {}
    for a in r.actions:
        key = (words(a["action"]), _done(a["outcome"]))
        seen[key] = seen.get(key, 0) + 1
    return [{"text": f"{c} x {t}" if c > 1 else t, "meaning": m} for (t, m), c in seen.items()]


def sentence(r: IncidentReport) -> str:
    """The one line under the headline: each action's result, the health check, who is paged."""
    parts = [f"{words(t)} {'failed' if m == 'failure' else 'done'}" for t, m in dict.fromkeys(_pairs(r))]
    final = r.meta.get("final_health_check")
    if final is not None:
        parts.append("health confirmed" if final else "health not confirmed")
    if r.escalation.get("paged"):
        parts.append(f"{r.escalation.get('team')} paged")
    return ". ".join(p[0].upper() + p[1:] for p in parts) + "." if parts else ""


def _pairs(r: IncidentReport) -> list[tuple[str, str]]:
    """Action name and meaning per action, the page itself left out (it is said last)."""
    return [(a["action"], _done(a["outcome"])) for a in r.actions if a["action"] != "page_oncall"]


def worst(r: IncidentReport) -> dict[str, Any] | None:
    """The alert metric with the largest peak over its limit."""
    return max(r.metrics, key=lambda m: m["peak"] / (m["slo"] or 1), default=None)


def tiles(r: IncidentReport) -> list[dict[str, Any]]:
    """The four tiles: cause, impact, what the agent did, what is next."""
    rc, esc, w = r.root_cause, r.escalation, worst(r)
    paged = bool(esc.get("paged"))
    impact = (
        {"big": w["service"], "small": f"{metric_label(w).split(' ', 1)[1]} {w['peak']}{unit(w['metric'])}"}
        if w
        else {"big": "no metrics", "small": ""}
    )
    return [
        {
            "label": "CAUSE",
            "icon": "box",
            "meaning": "guard",
            "big": words(str(rc.get("category"))).capitalize(),
            "small": str(rc.get("culprit_service")),
        },
        {"label": "IMPACT", "icon": "pulse", "meaning": "failure", **impact},
        {"label": "AGENT DID", "icon": "wrench", "meaning": "reasoning", "chips": did(r)},
        {
            "label": "NOW",
            "icon": "bell" if paged else "check",
            "meaning": "failure" if paged else "success",
            "big": str(esc.get("team")) if paged else r.status.capitalize(),
            "small": str(esc.get("page_id")) if paged else "",
        },
    ]


def next_steps(r: IncidentReport) -> list[dict[str, Any]]:
    """The follow-ups by priority, each with the read tool that helps to act on it."""
    ordered = sorted(r.follow_ups, key=lambda f: str(f.get("priority")))
    return [
        {
            "priority": str(f.get("priority")),
            "item": str(f.get("item")),
            "owner": str(f.get("owner")),
            **link(tool_for(str(f.get("item")))),
        }
        for f in ordered
    ]


def ctas() -> list[dict[str, str]]:
    """The hero buttons: the simulated endpoints of the page card."""
    return [link(t) for t in ENDPOINTS]
