"""The follow-up issue (step 3): title, lead, what happened and a checklist, made for every run, solved or not."""

from __future__ import annotations

import re

from incident_agent.journey import facts
from incident_agent.journey.fakes import BOT, ORG
from incident_agent.journey.shared import asset, document, esc, foot, ic, stepper
from incident_agent.report import limits
from incident_agent.report.schema import IncidentReport


def scrub(text: str) -> str:
    """Remove filler words (AC-JW5)."""
    pat = r"\b(" + "|".join(limits.FILLER) + r")\b\s*"
    return re.sub(pat, "", text, flags=re.I).strip()


def title(r: IncidentReport) -> str:
    """A title of at most six words: the first thing to do, else the do-now line, else the incident id."""
    src = facts.do_now(r) or (str(r.follow_ups[0]["item"]) if r.follow_ups else f"Review {r.incident_id}")
    return facts.title_words(src, limits.ISSUE_TITLE_WORDS)


def lead(r: IncidentReport) -> str:
    """One short lead paragraph: the action, who is paged, where the details are."""
    first = facts.short(facts.do_now(r) or (r.follow_ups[0]["item"] if r.follow_ups else r.summary), 100)
    who = (
        f" {facts.pager(r).split(',')[0]} is paged ({facts.pager(r).split(', ')[1]})."
        if facts.paged(r)
        else " Solved, nobody paged."
    )
    return scrub(first.rstrip(".") + "." + who + " Details in the report.")


def tasks(r: IncidentReport) -> list[dict[str, str]]:
    """The checklist: the do-now line first when a human is paged, then each next step with priority and owner."""
    team = str(r.escalation.get("team") or "")
    out = [{"text": facts.do_now(r), "small": f"now · {team}"}] if facts.paged(r) and facts.do_now(r) else []
    out += [{"text": s["text"], "small": f"{s['prio']} · {s['owner']}"} for s in facts.next_steps(r)]
    return out


def labels(r: IncidentReport) -> list[str]:
    """Labels: incident, severity, category and who made it."""
    return (
        ["incident", r.severity.lower(), str(r.root_cause.get("category")), "agent-created"]
        if r.severity
        else ["incident", "agent-created"]
    )


def assignee(r: IncidentReport) -> str:
    """The paged team, else the owner of the first follow-up."""
    if facts.paged(r):
        return str(r.escalation.get("team"))
    return str(r.follow_ups[0].get("owner")) if r.follow_ups else ""


def closed(r: IncidentReport) -> bool:
    """A solved incident gets the same issue, closed with the result."""
    return r.status == "RESOLVED" and not facts.paged(r)


def issue_markdown(r: IncidentReport, number: int) -> str:
    """The issue body as Markdown: lead, what happened, next steps with links, the step log."""
    out = [
        f"# {title(r)} (#{number})",
        "",
        lead(r),
        "",
        "## What happened",
        "",
        scrub(r.summary),
        "",
        "## Next steps",
        "",
    ]
    out += [f"- [ ] {t['text']} ({t['small']})" for t in tasks(r)]
    out += ["", "[Report](report.html) | [Chat](index.html)", "", "## Step log", ""]
    out += [f"- {o} {t}: {facts.short(x, 120)}" for o, t, x in facts.step_lines(r)]
    return "\n".join(out) + "\n"


def _label_chip(name: str) -> str:
    """One label with the colour of its kind."""
    col = {
        "incident": ("#ffebe9", "#cf222e"),
        "critical": ("#fff8c5", "#9a6700"),
        "high": ("#fff8c5", "#9a6700"),
        "agent-created": ("#e8e0fb", "#6d3fd1"),
    }
    bg, fg = col.get(name, ("#ddf4ff", "#0969da"))
    return f'<span class="lab2" style="background:{bg};color:{fg}">{esc(name)}</span>'


def render_issue(r: IncidentReport, number: int) -> str:
    """The issue as one standalone HTML page with the layout of the mock."""
    at = r.steps[-1].get("at", "")[:5] + " UTC" if r.steps else ""
    state = f'<span class="state{" closed" if closed(r) else ""}">{ic("gh")}{"Closed" if closed(r) else "Open"}</span>'
    task_html = "".join(
        f'<label class="task"><input type="checkbox"><span>{esc(t["text"])} <small>{esc(t["small"])}</small></span></label>'
        for t in tasks(r)
    )
    log = "".join(
        f'<li><span class="ts">{esc(o)}</span>{esc(t)}: {esc(facts.short(x, 120))}</li>'
        for o, t, x in facts.step_lines(r)
    )
    side_assignee = f"<section><h3>Assignees</h3>{esc(assignee(r))}</section>" if assignee(r) else ""
    body = (
        f'<div class="gh">{stepper("issue")}<div class="ghh"><div style="color:#57606a;font-size:14px">{ORG} / {esc(r.root_cause.get("culprit_service"))}</div>'
        f'<h1>{esc(title(r))} <span>#{number}</span></h1>{state} <span style="color:#57606a;font-size:14px;margin-left:6px">'
        f'<b>{BOT}</b> opened this issue at {at} · 0 comments</span></div><div class="gcols"><div>'
        f'<div class="cm"><div class="ch2"><b style="color:#1f2328">{BOT}</b><span style="background:#ddf4ff;color:#0969da;border-radius:99px;padding:0 7px;font-size:12px">bot</span> commented at {at}</div><div class="bd">'
        f'<p style="margin:0">{esc(lead(r))}</p><h2>What happened</h2><p style="margin:0">{esc(scrub(r.summary))}</p>'
        f"<h2>Next steps</h2>{task_html}<details><summary>Step log ({len(facts.step_lines(r))} events)</summary><ol>{log}</ol></details></div></div>"
        f'<p style="margin-top:16px"><a class="btn sm alt" href="report.html" style="text-decoration:none;color:#fff">{ic("ext")}Back to report</a> '
        f'<a class="lnk" href="notify.html" style="text-decoration:none">Next: page and email</a></p></div>'
        f'<div class="sb">{side_assignee}<section><h3>Labels</h3><div class="ghb">{"".join(_label_chip(x) for x in labels(r))}</div></section>'
        f'<section><h3>Linked</h3><a href="report.html">Report {esc(r.incident_id)}</a></section></div></div>{foot(r.meta)}</div>'
    )
    return document(f"Issue #{number} {title(r)}", asset("issue.css"), body)
