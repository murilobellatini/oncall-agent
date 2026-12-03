#!/usr/bin/env python3
"""Fail with a list when a release is not consistent across PRD, SPEC, indexes, VERSION, CHANGELOG, tags and releases.

Usage: python scripts/check_releases.py [--remote] [--base <ref>]
Offline (CI, pre-push): files, indexes, and a VERSION bump against the base. --remote also needs tags and releases.
Versions before 0.15.0 have no SPEC and are exempt from that rule; every newer version follows all rules.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from release_tag import changelog_versions, key, release_names, remote_tags  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIRST_WITH_SPEC = (0, 15, 0)


def pr_problems(base: str, version: str, log: str, tags: set[str]) -> list[str]:
    """Return the problems of a VERSION bump: no CHANGELOG entry, or a version that has a tag."""
    if base == version:
        return []
    bad = []
    if version not in changelog_versions(log):
        bad.append(f"releases: VERSION {version} has no CHANGELOG entry")
    if f"v{version}" in tags:
        bad.append(f"releases: VERSION {version} already has the tag v{version}")
    return bad


def file_problems(root: Path, versions: list[str]) -> list[str]:
    """Return one line per missing PRD, or SPEC from 0.15.0 on."""
    bad = []
    for v in versions:
        kinds = ["PRD", "SPEC"] if key(v) >= FIRST_WITH_SPEC else ["PRD"]
        bad += [
            f"releases: v{v} has no {k}-v{v}.md"
            for k in kinds
            if not (root / "specs/releases" / f"{k}-v{v}.md").exists()
        ]
    return bad


def index_problems(root: Path, versions: list[str]) -> list[str]:
    """Return one line per version missing from the release index, or from the spec index when it has a SPEC."""
    releases = (root / "specs/releases/README.md").read_text()
    index = (root / "specs/SPEC.md").read_text()
    bad = []
    for v in versions:
        if f"[v{v}]" not in releases:
            bad.append(f"releases: v{v} is missing from specs/releases/README.md")
        if (root / "specs/releases" / f"SPEC-v{v}.md").exists() and f"| v{v} |" not in index:
            bad.append(f"releases: v{v} is missing from specs/SPEC.md")
    return bad


def remote_problems(versions: list[str], current: str, tags: set[str], releases: set[str]) -> list[str]:
    """Return one line per version below VERSION without a tag or a release."""
    bad = []
    for v in sorted(versions, key=key):
        if v == current:
            continue
        bad += [f"releases: v{v} has no tag"] * (f"v{v}" not in tags)
        bad += [f"releases: v{v} has no release"] * (f"v{v}" not in releases)
    return bad


def run(root: Path, version: str, log: str, tags: set[str], releases: set[str] | None, base: str | None) -> int:
    """Run every rule, print the problems and a verdict, return the exit code."""
    versions = sorted(set(changelog_versions(log)) | {version}, key=key, reverse=True)
    bad = pr_problems(base, version, log, tags) if base else []
    bad += file_problems(root, versions) + index_problems(root, versions)
    if releases is not None:
        bad += remote_problems(versions, version, tags, releases)
    for line in bad:
        print(line)
    print(
        f"releases: failed, {len(bad)} problem{'s' * (len(bad) != 1)}"
        if bad
        else f"releases: ok, {len(versions)} versions"
    )
    return 1 if bad else 0


def base_version(ref: str) -> str | None:
    """Return VERSION as it is on the base ref, or None when the ref is missing."""
    done = subprocess.run(["git", "show", f"{ref}:VERSION"], cwd=ROOT, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def main(argv: list[str]) -> int:
    """Read the repo, choose offline or remote tags, and run the check."""
    remote = "--remote" in argv
    ref = argv[argv.index("--base") + 1] if "--base" in argv else "origin/main"
    if remote:
        tags = remote_tags()
    else:
        tags = set(subprocess.run(["git", "tag"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    log, version = (ROOT / "CHANGELOG.md").read_text(), (ROOT / "VERSION").read_text().strip()
    return run(ROOT, version, log, tags, release_names() if remote else None, base_version(ref))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
