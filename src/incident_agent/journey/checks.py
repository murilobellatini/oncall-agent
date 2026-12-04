"""Rule checks on a finished report: writing limits and order of steps. Each returns problems, empty when ok."""

from __future__ import annotations

import re
from dataclasses import fields
from pathlib import Path

from incident_agent.journey import facts, issue, mail
from incident_agent.journey.build import Journey
from incident_agent.report import limits
from incident_agent.report.render import render
from incident_agent.report.schema import IncidentReport

COMPETITORS = ("datadog", "incident.io", "pagerduty", "opsgenie", "rootly", "firehydrant", "bits ai", "splunk")
SIMULATED = ("tools", "chat", "issue", "page", "mail")
HREF = re.compile(r'href="([^"#][^"]*)"')


def writing_problems(r: IncidentReport) -> list[str]:
    """AC-JW1: every text field within its limit (characters), at most five next steps."""
    out = []
    for name, text, limit in (
        ("summary", r.summary, limits.WHAT_HAPPENED),
        ("why_human", r.why_human, limits.WHY_HUMAN),
        ("do_now", r.do_now, limits.DO_NOW),
    ):
        if len(text) > limit:
            out.append(f"{name} has {len(text)} characters, limit {limit}")
    done = " ".join(i["text"] for i in facts.what_agent_did(r))
    if len(done) > limits.WHAT_AGENT_DID:
        out.append(f"what the agent did has {len(done)} characters, limit {limits.WHAT_AGENT_DID}")
    if len(r.follow_ups) > limits.NEXT_STEPS_MAX:
        out.append(f"{len(r.follow_ups)} next steps, limit {limits.NEXT_STEPS_MAX}")
    out += [
        f"next step {i} has {len(str(f.get('item')))} characters, limit {limits.NEXT_STEP}"
        for i, f in enumerate(r.follow_ups, 1)
        if len(str(f.get("item"))) > limits.NEXT_STEP
    ]
    return out


def order_problems(r: IncidentReport) -> list[str]:
    """AC-JO3: times never go backwards; an action has reasoning before it in its step, an observation an action."""
    out: list[str] = []
    last = ""
    seen: dict[int, set[str]] = {}
    for s in r.steps:
        at = s.get("at", "")
        if at and last and at < last:
            out.append(f"step {s['n']}: time goes backwards ({at} after {last})")
        last = at or last
        kinds = seen.setdefault(s["n"], set())
        if s["type"] == "action" and "reasoning" not in kinds and s["category"] != "failsafe":
            out.append(f"step {s['n']}: action with no reasoning before it")
        if s["type"] == "observation" and "action" not in kinds:
            out.append(f"step {s['n']}: observation with no action before it")
        kinds.add(s["type"])
    return out


def _tag(rule: str, problems: list[str]) -> list[str]:
    """Prefix every problem with the id of the rule that found it."""
    return [f"{rule}: {p}" for p in problems]


def text_problems(r: IncidentReport) -> list[str]:
    """AC-JW2, JW3, JW5: the issue and the email follow the short style."""
    out = []
    if len(issue.title(r).split()) > limits.ISSUE_TITLE_WORDS:
        out.append("AC-JW2: issue title over six words")
    if not issue.lead(r) or "\n" in issue.lead(r) or not issue.tasks(r) and r.follow_ups:
        out.append("AC-JW2: issue needs a lead paragraph and a checklist")
    if len(mail.subject(r)) > limits.EMAIL_SUBJECT:
        out.append("AC-JW3: email subject too long")
    if len(mail.bullets(r)) > limits.EMAIL_BULLETS:
        out.append("AC-JW3: email has more than three bullets")
    words = re.compile(r"\b(" + "|".join(limits.FILLER) + r")\b", re.I)
    if words.search(issue.lead(r) + " " + issue.scrub(r.summary)):
        out.append("AC-JW5: filler word in the issue")
    return out


def link_problems(j: Journey) -> list[str]:
    """AC-JR3: every relative link of every page resolves; every panel a button opens exists."""
    out = []
    for name, text in j.files.items():
        if not name.endswith(".html"):
            continue
        out += [f"{name}: link to missing {h}" for h in HREF.findall(text) if "://" not in h and h not in j.files]
        panel = set(re.findall(r'data-open="(\w+)"', text))
        have = set(re.findall(r'"(\w+)": \{"url"', text))
        out += [f"{name}: button opens missing panel {k}" for k in panel - have if name == "report.html"]
    report = j.files.get("report.html", "")
    for name in ("index.html", "issue.html", "notify.html"):
        if name not in j.files:
            out.append(f"missing {name}")
    if "issue.html" not in report:
        out.append("report does not link the issue")
    return out


def assignment_problems(r: IncidentReport, j: Journey) -> list[str]:
    """AC-JA1 to JA9: the home assignment items, checked on one case."""
    rc, html = r.root_cause, j.files.get("report.html", "")
    out = []
    if r.incident_id not in render(r):
        out.append("AC-JA1: final report text not printed")
    if not all(rc.get(k) not in (None, "") for k in ("culprit_service", "version", "category", "confidence")):
        out.append("AC-JA2: root cause misses service, version, category or confidence")
    out += [f"AC-JA3: action {a['action']} not on the page" for a in r.actions if a["action"] not in html]
    if r.status == "RESOLVED" and facts.paged(r):
        out.append("AC-JA4: resolved run paged a human")
    if facts.paged(r) and not r.why_human:
        out.append("AC-JA4: paged without saying why")
    if any(e["type"] == "action" for e in r.steps) and "ev-r" not in html:
        out.append("AC-JA5: steps show no reasoning")
    deployed = f"{rc.get('version')} deployed {rc.get('deployed_at')}"
    if deployed not in html or str(r.meta.get("detected_at"))[:5] not in html:
        out.append("AC-JA7: version, deploy time or alert time missing")
    if "Simulated environment" not in html or not all(
        w in html.split("Simulated environment", 1)[1] for w in SIMULATED
    ):
        out.append("AC-JA8: footer does not name what is simulated")
    if not all(j.files.get(n) for n in ("index.html", "report.html", "issue.html", "notify.html")):
        out.append("AC-JA9: an output is missing")
    return out


def schema_doc_problems(root: Path) -> list[str]:
    """AC-JA6: `docs/reference/report-schema.md` explains every report field."""
    path = root / "docs" / "reference" / "report-schema.md"
    if not path.exists():
        return ["AC-JA6: docs/reference/report-schema.md is missing"]
    text = path.read_text()
    return [f"AC-JA6: field {f.name} is not explained" for f in fields(IncidentReport) if f"`{f.name}`" not in text]


def case_problems(r: IncidentReport, j: Journey) -> list[str]:
    """Every check of the CI job on one case; each problem starts with its criterion id."""
    out = _tag("AC-JW1", writing_problems(r)) + _tag("AC-JO3", order_problems(r))
    out += text_problems(r) + _tag("AC-JR3", link_problems(j)) + assignment_problems(r, j)
    allout = " ".join(j.files.values()).lower()
    out += [f"AC-JR5: {c} named" for c in COMPETITORS if c in allout]
    if re.search(r"\bADR\b", " ".join(j.files.values())):
        out.append("AC-JR5: the ADR is named")
    return out
