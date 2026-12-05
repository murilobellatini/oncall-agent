"""One case in, the whole journey out: chat, report, issue and email, with the stubs recording what they were told."""

from __future__ import annotations

from dataclasses import dataclass, field

from incident_agent.journey import facts, issue, mail
from incident_agent.journey.chat import items, render_chat
from incident_agent.journey.fakes import FakeGitHub, FakeMail, FakePager, FakeSlack
from incident_agent.journey.markdown import render_report_md
from incident_agent.journey.page import render_page
from incident_agent.report.schema import IncidentReport


@dataclass
class Journey:
    """The files of one case (name to text) and what each stub recorded."""

    files: dict[str, str]
    slack: FakeSlack = field(default_factory=FakeSlack)
    github: FakeGitHub = field(default_factory=FakeGitHub)
    pager: FakePager = field(default_factory=FakePager)
    mail: FakeMail = field(default_factory=FakeMail)
    issue_no: int = 0


def _drive_stubs(r: IncidentReport, j: Journey) -> None:
    """Call the stubs in the order of a real run: alert, one post edited per step, issue, page, mail, outcome."""
    j.slack.post(f"FIRING {r.incident_id}")
    msg = j.slack.post(f"Investigating {r.incident_id}")
    for n in range(1, len(items(r)) + 1):
        j.slack.edit(msg, f"Investigating {r.incident_id}: step {n} of {len(items(r))} done")
    j.issue_no = j.github.create_issue(
        issue.title(r), issue.issue_markdown(r, 0), issue.labels(r), issue.assignee(r), issue.closed(r)
    )
    if facts.paged(r):
        j.pager.notify(str(r.escalation.get("page_id")), str(r.escalation.get("team")), mail.subject(r))
    j.mail.send(mail.recipient(r), mail.subject(r), mail.email_text(r))
    j.slack.post(f"{facts.status_word(r)}: {facts.root_line(r)}")


def build_case(r: IncidentReport, case: str | None = None) -> Journey:
    """Render the four outputs of a finished report, linked to each other, and drive the stubs."""
    j = Journey(files={})
    _drive_stubs(r, j)
    n = j.issue_no
    j.files = {
        "index.html": render_chat(r, n),
        "report.html": render_page(r, n, case),
        "report.md": render_report_md(r, n),
        "issue.html": issue.render_issue(r, n),
        "issue.md": issue.issue_markdown(r, n),
        "notify.html": mail.render_mail(r, n),
        "email.txt": mail.email_text(r),
    }
    return j
