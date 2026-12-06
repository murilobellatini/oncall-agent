"""One case in, the whole journey out: chat, report, issue and email, with the stubs recording what they were told.

Also includes: functions to list and run cases (from cases.py) and to render reports as Markdown (from markdown.py).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from incident_agent.core.agent import Agent
from incident_agent.journey import facts, issue, mail
from incident_agent.journey.chat import items, render_chat
from incident_agent.journey.page import render_page
from incident_agent.journey.shared import FakeGitHub, FakeMail, FakePager, FakeSlack
from incident_agent.llm.scripted import ScriptedLLM, script_for
from incident_agent.report.schema import IncidentReport
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

# Constants from cases.py
ROOT = Path(__file__).resolve().parents[3]
SAMPLES = ROOT / "docs" / "sample-runs"
FREE_KEY = "https://aistudio.google.com/apikey"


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


# Markdown rendering (from markdown.py)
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


# Case functions (from cases.py)
def case_names() -> list[str]:
    """Every case: scenarios of the code and committed samples, sorted, without repeats."""
    samples = {p.stem for p in SAMPLES.glob("*.json")}
    return sorted(samples | set(scenarios()))


def sample(name: str) -> IncidentReport | None:
    """The committed sample run of a case, if there is one."""
    path = SAMPLES / f"{name}.json"
    return IncidentReport.from_dict(json.loads(path.read_text())) if path.exists() else None


def run_scripted(name: str) -> IncidentReport:
    """Run a scenario offline with its script: free, no key."""
    sc = scenarios()[name]
    llm = ScriptedLLM(script_for(name, sc.rollback_fails, sc))
    return Agent(World(sc), llm, out=lambda s: None).run()


def run_live(name: str, key: str) -> IncidentReport:
    """Run a scenario with the real model; the caller checked that a key exists."""
    from incident_agent.llm.gemini import GeminiClient

    os.environ.setdefault("GEMINI_API_KEY", key)
    return Agent(World(scenarios()[name]), GeminiClient(), out=lambda s: None).run()


def report_for(name: str, live: bool = False, key: str = "", scripted: bool = False) -> IncidentReport:
    """The report of a case: a live run when asked, a fresh scripted run when `scripted`, else the committed sample."""
    if live:
        return run_live(name, key)
    if scripted and name in scenarios():
        return run_scripted(name)
    return sample(name) or run_scripted(name)


def build_all(offline: bool = True) -> dict[str, Journey]:
    """Render the journey of every case (committed sample, else scripted run)."""
    _ = offline
    return {name: build_case(report_for(name), name) for name in case_names()}
