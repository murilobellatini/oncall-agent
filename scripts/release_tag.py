#!/usr/bin/env python3
"""Tag and release every CHANGELOG version that lacks one, on the merge commit or at the commit that set it.

Usage: python scripts/release_tag.py [--apply]   (default: print the plan, change nothing)
Rule: constitution, Versioned releases. Run by .github/workflows/ci.yml (step on main) on every push to main.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent


class Step(NamedTuple):
    """One thing to create: a tag (with its release) or only a release."""

    kind: str
    tag: str
    commit: str
    latest: bool
    tests: bool


def key(version: str) -> tuple[int, ...]:
    """Sort key of a version string."""
    return tuple(int(x) for x in version.split("."))


def changelog_versions(text: str) -> list[str]:
    """Return the versions in a CHANGELOG, newest first."""
    return re.findall(r"^## (\d+\.\d+\.\d+) ", text, re.M)


def first_commit(version: str, history: Iterable[tuple[str, str]]) -> str:
    """Return the first commit whose VERSION file says the version; history is (sha, VERSION text), oldest first."""
    for sha, text in history:
        if text.strip() == version:
            return sha
    raise ValueError(f"no commit sets VERSION to {version}")


def plan(
    versions: list[str], current: str, tags: set[str], releases: set[str], commit_of: Callable[[str], str], head: str
) -> list[Step]:
    """Return the steps to take, oldest first; raise when VERSION has no CHANGELOG entry."""
    if current not in versions:
        raise ValueError(f"VERSION {current} has no CHANGELOG entry")
    top = max(versions, key=key)
    steps = []
    for v in sorted(versions, key=key):
        tag = f"v{v}"
        if tag in tags and tag in releases:
            continue
        kind = "release" if tag in tags else "tag"
        commit = head if v == current else commit_of(v)
        steps.append(Step(kind, tag, commit, v == top, v == current))
    return steps


def sh(*args: str) -> str:
    """Run a command in the repo and return its output; raise when it fails."""
    done = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{' '.join(args)} failed ({done.returncode}): {done.stderr.strip()}")
    return done.stdout.strip()


def history() -> list[tuple[str, str]]:
    """Return (sha, VERSION text) for every commit that touched VERSION, oldest first."""
    shas = sh("git", "log", "--format=%H", "--reverse", "--", "VERSION").split()
    return [(s, sh("git", "show", f"{s}:VERSION")) for s in shas]


def remote_tags() -> set[str]:
    """Return the tag names on origin."""
    return set(re.findall(r"refs/tags/(\S+)$", sh("git", "ls-remote", "--tags", "origin"), re.M))


def release_names() -> set[str]:
    """Return the tag names of the GitHub releases (REST)."""
    out = sh("gh", "api", "repos/{owner}/{repo}/releases", "--paginate", "-q", ".[].tag_name")
    return set(out.split())


def apply(step: Step) -> None:
    """Create the tag when needed, then start release.yml for it."""
    if step.kind == "tag":
        # The REST API takes the default token; `git push` of an old tag is refused there.
        sh("gh", "api", "repos/{owner}/{repo}/git/refs", "-f", f"ref=refs/tags/{step.tag}", "-f", f"sha={step.commit}")
    sh(
        "gh",
        "workflow",
        "run",
        "release.yml",
        "-f",
        f"tag={step.tag}",
        "-f",
        f"latest={str(step.latest).lower()}",
        "-f",
        "tests=false",  # main already ran the tests; run release.yml by hand with tests=true to repeat them
    )


def main(argv: list[str]) -> int:
    """Print the plan and, with --apply, carry it out; return 1 on an error."""
    version = (ROOT / "VERSION").read_text().strip()
    versions = changelog_versions((ROOT / "CHANGELOG.md").read_text())
    try:
        steps = plan(
            versions,
            version,
            remote_tags(),
            release_names(),
            lambda v: first_commit(v, history()),
            sh("git", "rev-parse", "HEAD"),
        )
    except ValueError as err:
        print(f"release: {err}")
        return 1
    for s in steps:
        print(f"release: {s.kind} {s.tag} at {s.commit[:7]}")
        if "--apply" in argv:
            apply(s)
    print(f"release: {len(steps)} step{'s' * (len(steps) != 1)}" if steps else "release: nothing to do")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
