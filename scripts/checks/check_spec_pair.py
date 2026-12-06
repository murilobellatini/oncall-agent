#!/usr/bin/env python3
"""Fail unless a pull request carries one PRD and one SPEC for the issue it closes, agreeing on issue and version.

Usage: python scripts/checks/check_spec_pair.py --text "<PR body>" --files "<files>" [--ready] [--issue-text "<body>"]
`--files` defaults to `git diff --name-only origin/main`. Rules and messages: specs/releases/SPEC-v0.15.0.md (c).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)")
FILE = re.compile(r"specs/releases/(PRD|SPEC)-v(\d+\.\d+\.\d+)\.md$")
AC_LINE = re.compile(r"^- \*\*(AC[A-Z-]*[\d.]+)\*\*(.*)$", re.M)


def header(path: Path) -> dict[str, str]:
    """Read the `key: value` lines of a file's front matter."""
    text = path.read_text() if path.exists() else ""
    block = text.split("---")[1] if text.startswith("---") and text.count("---") >= 2 else ""
    return {k.strip(): v.strip() for k, _, v in (ln.partition(":") for ln in block.splitlines()) if v}


def links_missing(text: str, version: str) -> list[str]:
    """Return the pair files an issue text does not link (AC-R5.1)."""
    return [f"{k}-v{version}.md" for k in ("PRD", "SPEC") if f"{k}-v{version}.md" not in text]


def pair_files(files: list[str]) -> dict[str, list[tuple[str, str]]]:
    """Group the changed files into PRDs and SPECs as (path, version)."""
    out: dict[str, list[tuple[str, str]]] = {"PRD": [], "SPEC": []}
    for f in files:
        m = FILE.search(f)
        if m:
            out[m.group(1)].append((f, m.group(2)))
    return out


def file_problems(kind: str, path: str, version: str, issue: int | None, root: Path) -> list[str]:
    """Check one file's header against its name and the other file."""
    head, name = header(root / path), Path(path).name
    other = f"{'SPEC' if kind == 'PRD' else 'PRD'}-v{version}.md"
    bad = []
    if head.get("version") != version:
        bad.append(f"specs: {name} says version {head.get('version')}, its name says {version}")
    if head.get("spec" if kind == "PRD" else "prd") != other:
        bad.append(f"specs: {name} does not link {other}")
    elif not (root / "specs" / "releases" / other).exists():
        bad.append(f"specs: {other} does not exist")
    if issue is not None and head.get("issue") != str(issue):
        bad.append(f"specs: {name} says issue {head.get('issue')}, the PR closes #{issue}")
    return bad


def ac_problems(path: Path) -> list[str]:
    """Name every AC of a SPEC that cites no test."""
    return [
        f"specs: {a} names no test"
        for a, rest in AC_LINE.findall(path.read_text())
        if not re.search(r"\*Test:\s*`?\S", rest)
    ]


def problems(text: str, files: list[str], root: Path, version: str, ready: bool) -> list[str]:
    """Return one message per broken rule; an empty list means the pair is fine."""
    issues = list(dict.fromkeys(int(n) for n in CLOSING.findall(text or "")))
    if len(issues) != 1:
        return ["specs: the PR must close exactly one issue (`Closes #<n>`)"]
    n, found = issues[0], pair_files(files)
    missing = [f"specs: #{n} has no {k}-v*.md in this PR" for k in ("PRD", "SPEC") if not found[k]]
    if missing:
        return missing
    # A bundle PR carries one pair per issue: take the pair of the issue the PR closes in plain words.
    prd, pv = next((f for f in found["PRD"] if header(root / f[0]).get("issue") == str(n)), found["PRD"][0])
    spec, sv = next((s for s in found["SPEC"] if s[1] == pv), found["SPEC"][0])
    if pv != sv:
        return [f"specs: {Path(prd).name} and {Path(spec).name} differ in version"]
    bad = file_problems("PRD", prd, pv, None, root) + file_problems("SPEC", spec, sv, None, root)
    ph, sh = header(root / prd).get("issue"), header(root / spec).get("issue")
    if ph != sh:
        bad.append(f"specs: PRD says issue {ph}, SPEC says issue {sh}")
    elif ph != str(n):
        bad.append(f"specs: the pair says issue {ph}, the PR closes #{n}")
    if (root / spec).exists():
        bad += ac_problems(root / spec)
    if ready and pv != version:
        bad.append(f"specs: the pair is v{pv}, VERSION is {version}")
    return bad


def main(argv: list[str]) -> int:
    """Run the check on the PR body and files; return 1 when a rule fails."""
    arg = lambda flag: argv[argv.index(flag) + 1] if flag in argv else None  # noqa: E731
    text = arg("--text") or sys.stdin.read()
    files = (arg("--files") or "").split()
    if not files:
        import subprocess

        files = subprocess.run(
            ["git", "diff", "--name-only", "origin/main"], capture_output=True, text=True, cwd=ROOT
        ).stdout.split()
    version = (ROOT / "VERSION").read_text().strip()
    bad = problems(text, files, ROOT, version, "--ready" in argv)
    issue_text = arg("--issue-text")
    if issue_text is not None and not bad:
        bad = [
            f"specs: the issue text does not link {m}"
            for m in links_missing(issue_text, pair_files(files)["PRD"][0][1])
        ]
    for message in bad:
        print(message)
    if bad:
        print(f"specs: failed, {len(bad)} problem{'s' * (len(bad) != 1)}")
        return 1
    found = pair_files(files)
    prd = found["PRD"][0][0]
    spec = next(s for s, v in found["SPEC"] if v == found["PRD"][0][1])
    count = len(AC_LINE.findall((ROOT / spec).read_text()))
    print(f"specs: ok, {Path(prd).name} and {Path(spec).name} ({count} criteria, all name a test)")
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
