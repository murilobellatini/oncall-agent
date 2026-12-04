"""The simulated pages behind the links of the report: built from report fields; no data, no panel."""

from __future__ import annotations

from typing import Any

from incident_agent.journey.facts import link_label, paged
from incident_agent.journey.shared import esc
from incident_agent.report.glance import metric_label, unit
from incident_agent.report.schema import IncidentReport


def _kv(rows: list[tuple[str, str]]) -> str:
    """A definition list of label and value."""
    return '<dl class="kv">' + "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"


def _dash(r: IncidentReport) -> dict[str, str]:
    """Alert metrics now versus their limit."""
    rows = []
    for m in r.metrics:
        scale = max(m["peak"], m["slo"], m["after"]) or 1
        bad = ' class="bad"' if m["after"] > m["slo"] else ""
        rows.append(
            f"<div><small>{esc(metric_label(m))}</small><b{bad}>{m['after']}{esc(unit(m['metric']))}</b> "
            f"<em>limit {m['slo']} · peak {m['peak']}</em>"
            f'<div class="bar"><i style="width:{round(100 * m["after"] / scale, 1)}%"></i>'
            f'<u style="left:{round(100 * m["slo"] / scale, 1)}%"></u></div></div>'
        )
    html = f'<h4 id="pt">Dashboard summary</h4><div class="sub">Alert metrics, now vs limit</div><div class="m">{"".join(rows)}</div>'
    return {"url": f"sim://dashboard/{r.root_cause.get('culprit_service')}", "html": html}


def _deploy(r: IncidentReport) -> dict[str, str]:
    """The release of the culprit and the evidence the agent found."""
    rc = r.root_cause
    rows = [("Service", esc(rc.get("culprit_service"))), ("Version", esc(rc.get("version")))]
    if rc.get("deployed_at"):
        rows.insert(1, ("Deployed", esc(rc["deployed_at"]) + " UTC"))
    ev = "\n".join(f"{e.get('source')}: {e.get('finding')}" for e in r.evidence)
    html = f'<h4 id="pt">Release {esc(rc.get("version"))}</h4><div class="sub">Facts and evidence</div>{_kv(rows)}<pre>{esc(ev)}</pre>'
    return {"url": f"sim://deployments/{rc.get('culprit_service')}/{rc.get('version')}", "html": html}


def _lock(r: IncidentReport) -> dict[str, str]:
    """What blocked the last failed action."""
    tool = r.blocker.split(":", 1)[0]
    failed = [a for a in r.actions if a["outcome"].startswith("failed")]
    rows = [("Blocked action", esc(tool)), ("Tries", str(len(failed)))]
    html = f'<h4 id="pt">Blocker</h4><div class="sub">Last failed action</div>{_kv(rows)}<pre>{esc(r.blocker)}</pre>'
    return {"url": f"sim://blockers/{tool}", "html": html}


def _pager(r: IncidentReport) -> dict[str, str]:
    """The page sent to the team."""
    e = r.escalation
    rows = [("Team", esc(e.get("team"))), ("Reason", esc(e.get("reason"))), ("Severity", esc(r.severity))]
    if r.next_update:
        rows.append(("Next update", esc(r.next_update) + " UTC"))
    html = f'<h4 id="pt">Page {esc(e.get("page_id"))}</h4><div class="sub">{esc(e.get("team"))}</div>{_kv(rows)}'
    html += '<div class="cta"><a class="btn sm alt" href="notify.html" style="text-decoration:none">See the page and email</a></div>'
    return {"url": f"sim://pager/{e.get('page_id')}", "html": html}


def panels(r: IncidentReport) -> dict[str, dict[str, str]]:
    """Every panel the data supports: dashboard (metrics), release (version), blocker (a failed action), page."""
    out: dict[str, dict[str, str]] = {}
    if r.metrics:
        out["dash"] = _dash(r)
    if r.root_cause.get("version"):
        out["deploy"] = _deploy(r)
    if r.blocker:
        out["lock"] = _lock(r)
    if paged(r):
        out["pd"] = _pager(r)
    return out


def quick_links(r: IncidentReport, have: dict[str, Any]) -> list[tuple[str, str]]:
    """(panel key, label) of the buttons under the top card, only for panels that exist."""
    return [(k, link_label(r, k)) for k in ("dash", "lock", "deploy") if k in have]
