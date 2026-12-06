"""Pieces every journey page shares: the assets of the mock, icons, escaping, the stepper and the footer line.

Also includes: stubs for chat, GitHub, PagerDuty and mail (from fakes.py).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from typing import Any

ASSETS = Path(__file__).parent / "assets"
PAGES = {"chat": "index.html", "report": "report.html", "issue": "issue.html", "mail": "notify.html"}
STEPS = (("chat", "Alert in channel"), ("report", "Report"), ("issue", "Follow-up issue"), ("mail", "Page and email"))

# Fake stubs (from fakes.py)
ORG = "acme-payments"
WORKSPACE = "Acme Payments"
CHANNEL = "oncall-alerts"
BOT = "incident-agent"
FIRST_ISSUE = 123


def asset(name: str) -> str:
    """Text of a file in `assets/`."""
    return (ASSETS / name).read_text()


def esc(x: object) -> str:
    """HTML-escape any value."""
    return escape(str(x))


def ic(name: str) -> str:
    """An inline icon from the sprite."""
    return f'<svg class="i"><use href="#{name}"/></svg>'


def sev_class(severity: str) -> str:
    """The CSS class of a severity word."""
    return "sv-" + severity.lower() if severity else ""


def stepper(current: str) -> str:
    """The journey navigation of the mock: four steps, each a link to a sibling page."""
    links = "".join(
        f'<a href="{PAGES[k]}"{" class=on aria-current=step" if k == current else ""}><b>{i}</b>{label}</a>'
        for i, (k, label) in enumerate(STEPS, 1)
    )
    n = [k for k, _ in STEPS].index(current) + 1
    return f'<nav class="stepper" aria-label="Journey"><span class="lbl">Step {n} of 4</span>{links}</nav>'


def foot(meta: dict[str, object], extra: str = "") -> str:
    """The one footer line (AC-JA8): what is simulated and what is real."""
    real = "The model is a script (offline run)." if meta.get("model") == "offline-script" else "LLM calls are real."
    simulated = "Simulated environment: tools, chat, issue, page and mail are stubs."
    return f'<p class="sfoot">{simulated} {real}{" " + esc(extra) if extra else ""}</p>'


def document(title: str, css: str, body: str, script: str = "") -> str:
    """One standalone page: no network, styles and sprite inline."""
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{esc(title)}</title><style>{css}\n{asset('variant.css')}</style></head>"
        f"<body>{asset('sprite.svg')}{body}{script}</body></html>\n"
    )


# Fake stubs (from fakes.py)
@dataclass
class FakeSlack:
    """Records posted and edited chat messages; a message is posted once and then only edited."""

    posts: list[dict[str, Any]] = field(default_factory=list)
    edits: list[tuple[int, str]] = field(default_factory=list)

    def post(self, text: str) -> int:
        """Post one message and return its id."""
        self.posts.append({"channel": CHANNEL, "text": text})
        return len(self.posts) - 1

    def edit(self, message_id: int, text: str) -> None:
        """Edit a posted message in place."""
        self.edits.append((message_id, text))
        self.posts[message_id]["text"] = text


@dataclass
class FakeGitHub:
    """Records created issues; numbers count up from the first."""

    issues: list[dict[str, Any]] = field(default_factory=list)

    def create_issue(self, title: str, body: str, labels: list[str], assignee: str, closed: bool) -> int:
        """Record an issue and return its number."""
        number = FIRST_ISSUE + len(self.issues)
        self.issues.append(
            {"number": number, "title": title, "body": body, "labels": labels, "assignee": assignee, "closed": closed}
        )
        return number


@dataclass
class FakePager:
    """Records pages (the sim world already holds them; this one is what the journey notifies)."""

    pages: list[dict[str, Any]] = field(default_factory=list)

    def notify(self, page_id: str, team: str, text: str) -> None:
        """Record a push to the paged team."""
        self.pages.append({"page_id": page_id, "team": team, "text": text})


@dataclass
class FakeMail:
    """Records sent mails."""

    sent: list[dict[str, Any]] = field(default_factory=list)

    def send(self, to: str, subject: str, body: str) -> None:
        """Record one mail."""
        self.sent.append({"to": to, "subject": subject, "body": body})
