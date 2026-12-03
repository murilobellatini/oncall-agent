"""The Markdown view of a report: the same values as the HTML, in the same order, without HTML."""

from __future__ import annotations

from incident_agent.report.schema import IncidentReport
from incident_agent.report.view import briefing, bullets, metric_rows, step_rows


def render_markdown(r: IncidentReport) -> str:
    """Render the report as Markdown: briefing, metrics, bullets, then the step audit."""
    b = briefing(r)
    paged = f" | paged {b['paged']}" if b["paged"] else ""
    out = [
        f"# {b['status']}: {b['culprit']}",
        "",
        f"{b['incident_id']} | root cause {b['category']} | confidence {b['confidence']}{paged}",
        "",
        b["summary"],
        "",
    ]
    rows = metric_rows(r)
    if rows:
        out += ["| Metric | Baseline | Peak | SLO | After action |", "|---|---|---|---|---|"]
        out += [f"| {m['name']} | {m['baseline']} | {m['peak']} | {m['slo']} | {m['after']} |" for m in rows]
        out.append("")
    for title, items in bullets(r):
        out += [f"## {title}", ""] + [f"- {i}" for i in items] + [""]
    steps = step_rows(r)
    if steps:
        out += ["## Step audit", ""] + [f"{s['n']}. {s['type']}, {s['category']}: {s['text']}" for s in steps]
    return "\n".join(out).rstrip() + "\n"
