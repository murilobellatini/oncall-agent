"""The page and the email (step 4), written for the paged person: short subject, lead, three bullets, report link."""

from __future__ import annotations

from incident_agent.journey import facts
from incident_agent.journey.shared import asset, document, esc, foot, ic, stepper
from incident_agent.report import limits
from incident_agent.report.schema import IncidentReport


def subject(r: IncidentReport) -> str:
    """At most 60 characters: severity and the thing to do (or the summary)."""
    tag = f"[{r.severity}] " if r.severity else ""
    return facts.short(tag + (facts.do_now(r) or r.summary).rstrip("."), limits.EMAIL_SUBJECT)


def recipient(r: IncidentReport) -> str:
    """The paged team, else the owner of the first follow-up, else the on-call alias."""
    if facts.paged(r):
        return str(r.escalation.get("team"))
    return str(r.follow_ups[0].get("owner")) if r.follow_ups else "oncall"


def lead(r: IncidentReport) -> str:
    """One lead paragraph: the first sentence of the summary and a short question."""
    first = r.summary.split(". ")[0].rstrip(".") + "."
    return facts.short(first, 140) + (
        " Can you take it from here?" if facts.paged(r) else " No action needed. Any questions?"
    )


def bullets(r: IncidentReport) -> list[str]:
    """At most three bullets: do this now, the next step after it, when the next update comes."""
    out = [facts.do_now(r)] if facts.do_now(r) else []
    out += [s["text"] for s in facts.next_steps(r) if s["text"] != facts.do_now(r)][:1]
    out.append(f"Next update {r.next_update}." if r.next_update else "The alerts are back within limits.")
    return out[: limits.EMAIL_BULLETS]


def email_text(r: IncidentReport) -> str:
    """The email as plain text; the report link comes last."""
    lines = [f"Subject: {subject(r)}", f"To: {recipient(r)}", "", lead(r), ""]
    return "\n".join(lines + [f"- {b}" for b in bullets(r)] + ["", "Open the report: report.html"]) + "\n"


def render_mail(r: IncidentReport, issue_no: int | None = None) -> str:
    """The push (only when paged) and the email as one standalone page."""
    at = r.steps[-1].get("at", "")[:5] if r.steps else ""
    push = ""
    if facts.paged(r):
        push = (
            f'<div class="ph2"><div class="scr"><div style="font-size:12px;color:var(--mute);margin-bottom:8px">Lock screen · {at}</div>'
            f'<div class="push"><b style="color:var(--failure-ink)">{esc(r.escalation.get("page_id"))} · {esc(r.severity)} · {esc(r.escalation.get("team"))}</b>'
            f'{esc(facts.short(facts.do_now(r) or r.summary, 100))}</div><div style="display:grid;gap:8px;margin-top:12px">'
            f'<a class="btn sm" href="report.html" style="text-decoration:none;justify-content:center">{ic("ext")}Open report</a>'
            + (
                f'<a class="btn sm alt" href="issue.html" style="text-decoration:none;justify-content:center">{ic("gh")}View issue</a>'
                if issue_no
                else ""
            )
            + "</div></div></div>"
        )
    lis = "".join(f"<li>{esc(b)}</li>" for b in bullets(r))
    mail = (
        f'<div class="mail"><div class="mh"><b>{esc(subject(r))}</b><small>From: incident-agent · To: {esc(recipient(r))} · {at} UTC</small></div>'
        f'<div class="mb"><p>{esc(lead(r))}</p><ul style="margin:0 0 12px;padding-left:20px">{lis}</ul>'
        '<p style="margin:0"><a href="report.html">Open the report</a></p></div></div>'
    )
    body = (
        f'<div class="wrap">{stepper("mail")}<div class="ng">{push}{mail}</div>'
        f'<p style="margin-top:16px"><a class="lnk" href="index.html" style="text-decoration:none">Back to step 1</a></p>{foot(r.meta)}</div>'
    )
    return document(f"Page and email {r.incident_id}", asset("notify.css"), body)
