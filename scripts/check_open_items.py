#!/usr/bin/env python3
"""Fail any open item under `Check before closing` that is neither ticked nor `(owner)` with a link.

Usage: python scripts/check_open_items.py --text "<PR body>"   or   --issue 65
Reads the issues a PR closes (`Closes #n`) over REST, one call each; needs gh (token with issues:read).
Rule: constitution, Close only via Acceptance. Pure rules live in scripts/close_gate.py.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from close_gate import stuck_items  # noqa: E402

REPO = "murilobellatini/oncall-agent"
CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)")


def issue_numbers(text: str) -> list[int]:
    """Return the issue numbers a PR body closes, without repeats."""
    return list(dict.fromkeys(int(n) for n in CLOSING.findall(text or "")))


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


def main(argv: list[str]) -> int:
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
