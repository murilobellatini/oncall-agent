"""The standalone HTML report, built by the harness from the finished report. The model writes no HTML."""

from __future__ import annotations

from html import escape

from incident_agent.report import palette
from incident_agent.report.schema import IncidentReport
from incident_agent.report.view import briefing, bullets, metric_rows, step_rows

CSS = """
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:20px}
.badge{display:inline-block;padding:4px 14px;border-radius:99px;font-weight:700;letter-spacing:.08em;color:var(--bg)}
.badge.success{background:var(--success)}.badge.failure{background:var(--failure)}
h1{margin:10px 0 2px;font-size:26px}.sub{color:var(--observation)}.sub b{color:var(--ink)}
.lead{font-size:18px;margin:14px 0}
table{border-collapse:collapse;width:100%;margin:10px 0}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:right}
th:first-child,td:first-child{text-align:left}th{color:var(--observation);font-weight:400;font-size:13px}
tr.over td:last-child{color:var(--failure);font-weight:700}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:6px 18px;margin:14px 0}
h2{font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--observation)}
li{margin:3px 0}summary{cursor:pointer;font-weight:700;padding:8px 0}
.step{margin:6px 0;padding:6px 10px;border-left:3px solid var(--c);overflow-wrap:anywhere}
.step b{color:var(--c);font-size:12px;text-transform:uppercase}
.step.failure{--c:var(--failure)}.step.guard{--c:var(--guard)}.step.reasoning{--c:var(--reasoning)}
.step.action{--c:var(--action)}.step.observation{--c:var(--observation)}.step.success{--c:var(--success)}
"""


def _cell(value: object) -> str:
    """One table cell."""
    return f"<td>{escape(str(value))}</td>"


def metrics_table(r: IncidentReport) -> str:
    """The small metrics table, empty for an old report without metrics."""
    rows = metric_rows(r)
    if not rows:
        return ""
    head = "".join(f"<th>{t}</th>" for t in ("Metric", "Baseline", "Peak", "SLO", "After action"))
    body = "".join(
        f'<tr class="metric{" over" if m["over"] else ""}">'
        + "".join(_cell(m[k]) for k in ("name", "baseline", "peak", "slo", "after"))
        + "</tr>"
        for m in rows
    )
    return f"<table><tr>{head}</tr>{body}</table>"


def briefing_html(r: IncidentReport) -> str:
    """Level one: badge, culprit, category, confidence, summary and the metrics table."""
    b = briefing(r)
    paged = f" &middot; paged <b>{escape(b['paged'])}</b>" if b["paged"] else ""
    return (
        f'<span class="badge {b["meaning"]}">{escape(b["status"])}</span>'
        f"<h1>{escape(b['culprit'])}</h1>"
        f'<div class="sub">{escape(b["incident_id"])} &middot; root cause <b>{escape(b["category"])}</b>'
        f" &middot; confidence <b>{b['confidence']}</b>{paged}</div>"
        f'<p class="lead">{escape(b["summary"])}</p>' + metrics_table(r)
    )


def bullets_html(r: IncidentReport) -> str:
    """Level two: the five bullet lists."""
    lists = "".join(
        f"<h2>{title}</h2><ul>" + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>"
        for title, items in bullets(r)
    )
    return f"<section>{lists}</section>"


def audit_html(r: IncidentReport) -> str:
    """Level three: the closed step audit, empty for an old report without steps."""
    rows = step_rows(r)
    if not rows:
        return ""
    steps = "".join(
        f'<div class="step {s["meaning"]}"><b>{s["n"]} {s["type"]}, {s["category"]}</b> {escape(s["text"])}</div>'
        for s in rows
    )
    return f"<section><details><summary>Step audit ({len(rows)} steps)</summary>{steps}</details></section>"


def render_html(r: IncidentReport) -> str:
    """The whole page: one file, no script, no link, colours from the palette."""
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>Incident report {escape(r.incident_id)}</title>"
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<style>{palette.css_vars()}{CSS}</style></head><body><main>"
        f"{briefing_html(r)}{bullets_html(r)}{audit_html(r)}</main></body></html>\n"
    )
