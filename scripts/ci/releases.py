#!/usr/bin/env python3
"""Release tooling in one file: check, tag and notes.

Usage: python scripts/ci/releases.py check [--remote] [--base <ref>]   consistent across PRD, SPEC, indexes, VERSION, CHANGELOG, tags
       python scripts/ci/releases.py tag [--apply]                     tag and release every CHANGELOG version that lacks one
       python scripts/ci/releases.py notes vX.Y.Z | --publish-all      release notes with permalinks to PRD, spec and report
Offline `check` (CI, pre-push) tests files, indexes and a VERSION bump against the base; --remote also needs tags and releases.
Versions before 0.15.0 have no SPEC and are exempt from that rule. Rule: constitution, Versioned releases.
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
REPO = "https://github.com/murilobellatini/oncall-agent"
FIRST_WITH_SPEC = (0, 15, 0)

# ---- tag: the tags and releases a CHANGELOG asks for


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
    """Return the first commit whose VERSION says the version, else the first one that says a higher version.

    history is (sha, VERSION text), oldest first. A squash merge can jump over versions (0.79.0 to 0.79.3 in one
    commit), so a skipped version is tagged at the commit that first reached it.
    """
    seen = [(sha, text.strip()) for sha, text in history]
    for sha, text in seen:
        if text == version:
            return sha
    for sha, text in seen:
        if key(text) >= key(version):
            return sha
    raise ValueError(f"no commit sets VERSION to {version} or higher")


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


def tag_main(argv: list[str]) -> int:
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


# ---- check: one list of problems across files, indexes, tags and releases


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


def await_releases(
    versions: list[str],
    current: str,
    tags: set[str],
    fetch: Callable[[], set[str]],
    sleep: Callable[[float], object],
    tries: int = 20,
    delay: int = 15,
) -> set[str]:
    """Return the release names once every tag below `current` has one, polling at most `tries` times.

    The tag step starts the Release workflows and the check runs right after, so a release may still be
    building. Only releases of tags that exist are waited for; a missing tag fails at once.
    """

    def pending(have: set[str]) -> list[str]:
        """Return the tags below current that exist but have no release yet."""
        return [f"v{v}" for v in versions if v != current and f"v{v}" in tags and f"v{v}" not in have]

    have = fetch()
    for _ in range(tries):
        if not pending(have):
            return have
        sleep(delay)
        have = fetch()
    if pending(have):
        print(f"releases: still missing after {tries * delay} s: {', '.join(pending(have))}")
    return have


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


def check_main(argv: list[str]) -> int:
    """Read the repo, choose offline or remote tags, and run the check."""
    remote = "--remote" in argv
    ref = argv[argv.index("--base") + 1] if "--base" in argv else "origin/main"
    if remote:
        tags = remote_tags()
    else:
        tags = set(subprocess.run(["git", "tag"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    log, version = (ROOT / "CHANGELOG.md").read_text(), (ROOT / "VERSION").read_text().strip()
    releases = None
    if remote:
        versions = changelog_versions(log)
        releases = await_releases(versions, version, tags, release_names, time.sleep)
    return run(ROOT, version, log, tags, releases, base_version(ref))


# ---- notes: the release body


def git(*args: str) -> str:
    """Run git in the repo and return its output."""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def exists(tag: str, path: str) -> bool:
    """Exists."""
    return subprocess.run(["git", "cat-file", "-e", f"{tag}:{path}"], cwd=ROOT, capture_output=True).returncode == 0


def release_tags() -> list[str]:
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
    ts = release_tags()
    i = ts.index(tag)
    rows.append(
        f"- [Changes since {ts[i - 1]}]({REPO}/compare/{ts[i - 1]}...{tag})"
        if i
        else f"- [Source at {tag}]({REPO}/tree/{tag})"
    )
    return f"{body}\n\n### Traceability at this release\n\n" + "\n".join(r for r in rows if r) + "\n"


def notes_main(argv: list[str]) -> int:
    """Main."""
    if argv[0] == "--publish-all":
        for tag in release_tags():
            subprocess.run(
                ["gh", "release", "edit", tag, "--notes", notes(tag)], cwd=ROOT, check=False, capture_output=True
            )
            print("updated", tag)
    else:
        print(notes(argv[0]))
    return 0


COMMANDS = {"check": check_main, "tag": tag_main, "notes": notes_main}


def main(argv: list[str]) -> int:
    """Run the named command (check, tag or notes) with the rest of the arguments."""
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
