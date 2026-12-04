"""Stand-ins for chat, GitHub, PagerDuty and mail: each records the call and sends nothing. The names are simulation settings."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

ORG = "acme-payments"
WORKSPACE = "Acme Payments"
CHANNEL = "oncall-alerts"
BOT = "incident-agent"
FIRST_ISSUE = 123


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
