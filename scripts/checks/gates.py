#!/usr/bin/env python3
"""The three board gates in one file: go, close and open.

Usage: python scripts/checks/gates.py go [--draft] --text "<PR body>" | --issue 40
         the card of the issue is in In Development (--draft: a spec PR, also Specification or Spec Review)
       python scripts/checks/gates.py close [--text "<PR body>"]
         closed issues sit in Acceptance, with a reason and ticked checks
       python scripts/checks/gates.py open --text "<PR body>" | --issue 65
         every open check is ticked, or `(owner)` with a link
All need gh (project scope for go and close, issues:read for open). Rule: constitution, Close only via Acceptance.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "board"))
from sync_board import (  # noqa: E402
    IN_DEVELOPMENT,
    SPEC_REVIEW,
    SPECIFICATION,
    board_cards,
    owner_items,
    stuck_items,
)
from sync_board import problems as close_problems  # noqa: E402

OWNER = "murilobellatini"
PROJECT = 1
REPO = "murilobellatini/oncall-agent"
CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)")
CLOSES = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)")

# ---- go

CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)")


class GhError(RuntimeError):
    """The gh call failed; the message carries its exit code and stderr."""


def closed_issues(body: str) -> list[int]:
    """Return the issue numbers a pull request body closes, without repeats."""
    return list(dict.fromkeys(int(n) for n in CLOSING.findall(body or "")))


def violations(issues: list[int], statuses: dict[int, str], draft: bool = False) -> list[str]:
    """Return one message per closed issue whose card is not allowed (drafts: also Specification, Spec Review)."""
    if not issues:
        return ["the PR closes no issue: add `Closes #<n>` for a card in In Development"]
    allowed = {SPECIFICATION, SPEC_REVIEW, IN_DEVELOPMENT} if draft else {IN_DEVELOPMENT}
    want = f"one of {', '.join(sorted(allowed))}" if draft else f"'{IN_DEVELOPMENT}'"
    return [
        f"#{n} is '{statuses.get(n, 'not on the board')}', not {want}" for n in issues if statuses.get(n) not in allowed
    ]


def board_statuses() -> dict[int, str]:
    """Read issue number -> card status for the whole board through gh."""
    done = subprocess.run(
        ["gh", "project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200"],
        capture_output=True,
        text=True,
    )
    if done.returncode != 0:
        raise GhError(f"gh failed (exit {done.returncode}): {done.stderr.strip()}")
    items = json.loads(done.stdout)["items"]
    return {i["content"]["number"]: i.get("status", "") for i in items if i.get("content", {}).get("number")}


def go_main(argv: list[str]) -> int:
    """Check the issues named by --issue or found in --text; return 1 when one is not in In Development."""
    issues: list[int] = []
    if "--issue" in argv:
        issues = [int(argv[argv.index("--issue") + 1])]
    elif "--text" in argv:
        issues = closed_issues(argv[argv.index("--text") + 1])
    else:
        issues = closed_issues(sys.stdin.read())
    try:
        statuses = board_statuses()
    except GhError as error:
        print(f"gate: {error}")
        return 1
    bad = violations(issues, statuses, draft="--draft" in argv)
    for message in bad:
        print(f"gate: {message}")
    if not bad:
        print(f"gate: ok, {', '.join(f'#{n}' for n in issues)} in {IN_DEVELOPMENT}")
    return 1 if bad else 0


# ---- close


def scoped(cards: list[dict], text: str) -> list[dict]:
    """Keep only the cards of the issues a PR body closes."""
    wanted = {int(n) for n in CLOSES.findall(text or "")}
    return [c for c in cards if c["number"] in wanted]


def close_main(argv: list[str]) -> int:
    """Check the cards (all, or those a PR closes), print one line per problem and the owner's open items."""
    cards = board_cards()
    if "--text" in argv:
        cards = scoped(cards, argv[argv.index("--text") + 1])
    bad = [p for c in cards for p in close_problems(c)]
    for c in cards:
        for item in owner_items(c) if c["status"] == "Acceptance" else []:
            print(f"#{c['number']}: owner to tick: {item}")
    for line in bad:
        print(line)
    print("close gate: " + (f"failed, {len(bad)} problem{'s' * (len(bad) != 1)}" if bad else "ok"))
    return 1 if bad else 0


# ---- open


def issue_numbers(text: str) -> list[int]:
    """Return the issue numbers a PR body closes, without repeats."""
    return list(dict.fromkeys(int(n) for n in CLOSES.findall(text or "")))


def issue_body(number: int) -> str:
    """Read one issue body over REST (no GraphQL)."""
    done = subprocess.run(["gh", "api", f"repos/{REPO}/issues/{number}"], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"gh failed for #{number} (exit {done.returncode}): {done.stderr.strip()}")
    return json.loads(done.stdout).get("body") or ""


def problems(number: int, body: str) -> list[str]:
    """Return one message per open item nobody owns, naming the issue and the item."""
    return [
        f"#{number}: open item with no owner link: {item}. Tick it, or end it with (owner) and a link."
        for item in stuck_items(body)
    ]


def open_main(argv: list[str]) -> int:
    """Check the issues named by --issue or closed in --text; return 1 when any item is stuck."""
    if "--issue" in argv:
        numbers = [int(argv[argv.index("--issue") + 1])]
    else:
        numbers = issue_numbers(argv[argv.index("--text") + 1] if "--text" in argv else sys.stdin.read())
    try:
        bad = [p for n in numbers for p in problems(n, issue_body(n))]
    except RuntimeError as error:
        print(f"open items: {error}")
        return 1
    for line in bad:
        print(line)
    print("open items: " + (f"failed, {len(bad)} problem{'s' * (len(bad) != 1)}" if bad else "ok"))
    return 1 if bad else 0


COMMANDS = {"go": go_main, "close": close_main, "open": open_main}


def main(argv: list[str]) -> int:
    """Run the named gate (go, close or open) with the rest of the arguments."""
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
