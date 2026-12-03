#!/usr/bin/env python3
"""Build release notes with full traceability: changelog + permalinks to PRD, spec and traceability report at that tag.

Usage: python scripts/release_notes.py vX.Y.Z            print the notes
       python scripts/release_notes.py --publish-all     (re)write notes of every existing release with gh
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/murilobellatini/oncall-agent"


def git(*args: str) -> str:
    """Git."""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def exists(tag: str, path: str) -> bool:
    """Exists."""
    return subprocess.run(["git", "cat-file", "-e", f"{tag}:{path}"], cwd=ROOT, capture_output=True).returncode == 0


def tags() -> list[str]:
    """Tags."""
    return sorted(git("tag").split(), key=lambda t: [int(x) for x in t.lstrip("v").split(".")])


def changelog_parts(version: str) -> tuple[str, str]:
    """(leading paragraph, bullet list) of a version in CHANGELOG.md."""
    text = (ROOT / "CHANGELOG.md").read_text()
    m = re.search(rf"## {re.escape(version)} - [\d-]+\n(.*?)(?=\n## |\Z)", text, re.S)
    lines = m.group(1).strip().splitlines() if m else []
    lead = " ".join(x.strip() for x in lines if x.strip() and not x.startswith(("- ", "**")))
    bullets = "\n".join(x for x in lines if x.startswith("- "))
    return lead, bullets


def changelog_body(version: str) -> str:
    """Changelog body."""
    text = (ROOT / "CHANGELOG.md").read_text()
    m = re.search(rf"## {re.escape(version)} - [\d-]+\n(.*?)(?=\n## |\Z)", text, re.S)
    return m.group(1).strip() if m else ""


def notes(tag: str) -> str:
    """Notes."""
    lead, bullets = changelog_parts(tag.lstrip("v"))
    body = f"{lead}\n\n### What changed\n\n{bullets}" if bullets else "See CHANGELOG.md."
    link = lambda label, path: f"- [{label}]({REPO}/blob/{tag}/{path})" if exists(tag, path) else ""  # noqa: E731
    rp = f"specs/releases/PRD-{tag}.md"
    rows = [
        link(f"PRD for {tag}", rp) if exists(tag, rp) else f"- [PRD for {tag} (backfilled)]({REPO}/blob/main/{rp})",
        link("Product requirements (product level)", "specs/PRD.md"),
    ]
    sp = f"specs/releases/SPEC-{tag}.md"
    rows.append(
        link(f"SPEC for {tag} (acceptance criteria)", sp)
        or link("Spec index (acceptance criteria)", "specs/SPEC.md")
        or f"- [Spec index (acceptance criteria)]({REPO}/blob/main/specs/SPEC.md)"
    )
    rows += [
        link("Traceability report (criterion, test, result)", "docs/traceability.md"),
        link("Constitution", "CONSTITUTION.md"),
    ]
    ts = tags()
    i = ts.index(tag)
    rows.append(
        f"- [Changes since {ts[i - 1]}]({REPO}/compare/{ts[i - 1]}...{tag})"
        if i
        else f"- [Source at {tag}]({REPO}/tree/{tag})"
    )
    return f"{body}\n\n### Traceability at this release\n\n" + "\n".join(r for r in rows if r) + "\n"


def main() -> None:
    """Main."""
    if sys.argv[1] == "--publish-all":
        for tag in tags():
            subprocess.run(
                ["gh", "release", "edit", tag, "--notes", notes(tag)], cwd=ROOT, check=False, capture_output=True
            )
            print("updated", tag)
    else:
        print(notes(sys.argv[1]))


if __name__ == "__main__":
    main()
