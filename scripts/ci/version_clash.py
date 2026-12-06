#!/usr/bin/env python3
"""Fail a PR whose VERSION is already taken, and a README banner that shows another version.

Usage: python scripts/ci/version_clash.py check <pr number> [--base origin/main]
Taken means: a tag or release on main, or the VERSION of another open PR that bumps it. The banner is the hero
image of README.md; `python scripts/generators/make_diagrams.py --banners` rewrites it. Needs gh in CI.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "murilobellatini/oncall-agent"
HERO = "docs/assets/banners/hero.svg"


def clash_problems(version: str, main_version: str, tags: set[str], others: dict[int, str]) -> list[str]:
    """Return one line per reason the PR's VERSION is taken (a tag on main, or another open PR's bump)."""
    if version == main_version:
        return []  # the PR does not bump
    bad = []
    if f"v{version}" in tags:
        bad.append(f"version: {version} already has the tag v{version} on main")
    bad += [
        f"version: {version} is also the VERSION of open PR #{n}" for n, v in sorted(others.items()) if v == version
    ]
    return bad


def banner_problems(version: str, svg: str) -> list[str]:
    """Return a problem when the hero banner names another version than VERSION."""
    shown = re.search(r"SPEC-DRIVEN · v([\d.]+)<", svg)
    if shown and shown.group(1) == version:
        return []
    seen = shown.group(1) if shown else "?"
    return [f"version: the README banner shows v{seen}, VERSION is {version}: run make_diagrams.py --banners"]


def gh(*args: str) -> str:
    """Run gh and return stdout."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr.strip())
    return done.stdout


def other_versions(own: int, main_version: str) -> dict[int, str]:
    """Return {PR number: VERSION} of the other open PRs whose VERSION differs from main's."""
    prs = json.loads(gh("pr", "list", "--state", "open", "--json", "number,headRefOid"))
    found = {}
    for pr in prs:
        if pr["number"] == own:
            continue
        try:
            v = gh(
                "api",
                "-H",
                "Accept: application/vnd.github.raw",
                f"repos/{REPO}/contents/VERSION?ref={pr['headRefOid']}",
            ).strip()
        except RuntimeError:
            continue
        if v and v != main_version:
            found[pr["number"]] = v
    return found


def main(argv: list[str]) -> int:
    """Run both checks for the PR in argv; print the problems, exit 1 when any."""
    if len(argv) < 2 or argv[0] != "check":
        print("usage: version_clash.py check <pr number> [--base origin/main]")
        return 1
    base = argv[argv.index("--base") + 1] if "--base" in argv else "origin/main"
    version = (ROOT / "VERSION").read_text().strip()
    main_version = subprocess.run(
        ["git", "show", f"{base}:VERSION"], cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()
    tags = set(subprocess.run(["git", "tag"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    try:
        others = other_versions(int(argv[1]), main_version)
    except RuntimeError as exc:
        print(f"version: could not list the open PRs ({exc})")
        return 1
    bad = clash_problems(version, main_version, tags, others) + banner_problems(version, (ROOT / HERO).read_text())
    for line in bad:
        print(line)
    print(f"version: failed, {len(bad)} problem{'s' * (len(bad) != 1)}" if bad else f"version: ok, {version} is free")
    return 1 if bad else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
