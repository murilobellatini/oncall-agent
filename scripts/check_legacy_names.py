#!/usr/bin/env python3
"""Fail when an old board or column name is still in the repo.

Usage: python scripts/check_legacy_names.py
Scans tracked text files; prints file:line for each hit and returns 1. History (changelog, runs, old PRDs) is skipped.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [
    r"Go \(Claude works\)",
    r"Review \(you check\)",
    r"Blocked \(unblock me\)",
    r"On-call agent: work board",
    r"\bGo column\b",
    r"\bin Go\b",
    r"\bto Go\b",
    r"\bGo gate\b",
    r"\bcards? in Go\b",
    r"\bOn Hold\b",
]
LEGACY = re.compile("|".join(PATTERNS))
SKIP = (
    "CHANGELOG.md",
    "runs/",
    "specs/releases/",
    "scripts/check_legacy_names.py",
    "tests/unit/test_check_legacy_names.py",
)


def tracked_files(root: Path) -> list[str]:
    """Return the git-tracked and untracked-but-not-ignored files under root."""
    done = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    return [f for f in done.stdout.splitlines() if not f.startswith(SKIP)]


def find_hits(root: Path) -> list[str]:
    """Return `file:line: text` for every line holding an old name."""
    hits = []
    for name in tracked_files(root):
        try:
            lines = (root / name).read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        hits += [f"{name}:{n}: {line.strip()[:100]}" for n, line in enumerate(lines, 1) if LEGACY.search(line)]
    return hits


def main() -> int:
    """Print every hit and return 1 when there is one."""
    hits = find_hits(ROOT)
    for hit in hits:
        print(f"legacy name: {hit}")
    if not hits:
        print("legacy names: none left")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
