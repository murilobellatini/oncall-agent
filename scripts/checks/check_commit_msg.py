#!/usr/bin/env python3
"""Check that a commit subject (or pull request title) is readable at a glance.

Usage: python scripts/checks/check_commit_msg.py <file-with-message>   (commit-msg hook)
       python scripts/checks/check_commit_msg.py --text "feat(x): plain words"
Rule: type(scope): plain words, at most 60 characters, lowercase start, no full stop.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

TYPES = "feat|fix|docs|ci|chore|refactor|test|perf"
PATTERN = re.compile(rf"^({TYPES})(\([a-z0-9-]+\))?!?: [a-z0-9].*[^.\s]$")
MAX_LEN = 60


def problems(subject: str) -> list[str]:
    """Return what is wrong with a subject line (empty list when fine)."""
    if subject.startswith(("Merge ", "Revert ")):
        return []
    found = []
    if len(subject) > MAX_LEN:
        found.append(f"{len(subject)} characters, the limit is {MAX_LEN}")
    if not PATTERN.match(subject):
        found.append(
            f"use 'type(scope): plain words' with type one of {TYPES.replace('|', ', ')}; lowercase start; no full stop"
        )
    return found


def main() -> int:
    """Main."""
    if sys.argv[1] == "--text":
        subject = sys.argv[2]
    else:
        subject = Path(sys.argv[1]).read_text().splitlines()[0] if Path(sys.argv[1]).read_text().strip() else ""
    bad = problems(subject.strip())
    for b in bad:
        print(f"commit message: {b}\n  got: {subject}", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main())
