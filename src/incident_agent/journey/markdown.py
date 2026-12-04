"""The Markdown view of the report: the same fields and order as the page, without HTML."""

from __future__ import annotations

from incident_agent.journey import facts
from incident_agent.report.schema import IncidentReport


def render_report_md(r: IncidentReport, issue_no: int | None = None) -> str:
    """The report as Markdown, only from report fields."""
    head = f"# {facts.status_word(r)}" + (f" ({r.severity})" if r.severity else "")
    out = [head, "", f"- Root cause: {facts.root_line(r)}"]
    out.append(f"- Paged: {facts.pager(r)}" if facts.paged(r) else "- Paged: nobody, no human needed")
    if facts.do_now(r):
        out.append(f"- Do this now: {facts.do_now(r)}")
    if r.next_update:
        out.append(f"- Next update: {r.next_update}")
    out += ["", "## What happened", "", r.summary, "", "## What the agent did", ""]
    out += [f"- {i['text']} ({i['chip']})" for i in facts.what_agent_did(r)] or ["- No action taken."]
    if facts.paged(r) and r.why_human:
        out += ["", "## Why a human is needed", "", r.why_human]
    out += ["", "## Next steps", ""]
    out += [f"{n}. {s['text']} ({s['prio']}, {s['owner']})" for n, s in enumerate(facts.next_steps(r), 1)]
    if issue_no:
        out += ["", f"Follow-up issue: [#{issue_no}](issue.html)"]
    lines = facts.step_lines(r)
    if lines:
        out += ["", f"## Steps ({len(facts.event_rows(r))})", ""]
        out += [f"- {o} {t}: {x}" for o, t, x in lines]
    return "\n".join(out) + "\n"
