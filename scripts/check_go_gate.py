#!/usr/bin/env python3
"""Fail unless the card of the issue a pull request closes is in In Development.

Usage: python scripts/check_go_gate.py [--draft] --text "<PR body>"   or   ... --issue 40
With --draft (a draft PR holds specs, no build) the card may also be in Specification or Spec Review.
Reads `Closes #n` / `Fixes #n`, looks the card up on the project board through gh (needs the read:project scope).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from board_names import IN_DEVELOPMENT, SPEC_REVIEW, SPECIFICATION  # noqa: E402

OWNER = "murilobellatini"
PROJECT = 1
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


def main(argv: list[str]) -> int:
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
