"""Release tags and releases made from VERSION and the CHANGELOG (specs/releases/SPEC-v0.31.0.md RT1, RT2)."""

import importlib.util
from pathlib import Path

import pytest

path = Path(__file__).parents[2] / "scripts" / "ci/releases.py"
spec = importlib.util.spec_from_file_location("release_tag", path)
assert spec and spec.loader
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)

COMMITS = {"0.13.1": "065cfd0", "0.14.0": "a41fedc", "0.14.1": "4157abf", "0.15.0": "612cf77"}


def of(version: str) -> str:
    """Return the fake commit that set a version."""
    return COMMITS.get(version, "c" + version)


def test_new_version_gets_tag_on_head_and_release() -> None:
    """A VERSION with no tag and a CHANGELOG entry: tag on the merge commit, then the release (AC-RT1.1)."""
    steps = rt.plan(["0.2.0", "0.1.0"], "0.2.0", {"v0.1.0"}, {"v0.1.0"}, of, "headsha")
    assert [(s.kind, s.tag, s.commit) for s in steps] == [("tag", "v0.2.0", "headsha")]
    assert steps[0].latest and steps[0].tests


def test_nothing_to_do_when_all_exists_and_release_only_when_missing() -> None:
    """Re-running is a no-op; a tag without a release only creates the release (AC-RT1.2)."""
    assert rt.plan(["0.1.0"], "0.1.0", {"v0.1.0"}, {"v0.1.0"}, of, "h") == []
    steps = rt.plan(["0.1.0"], "0.1.0", {"v0.1.0"}, set(), of, "h")
    assert [(s.kind, s.tag) for s in steps] == [("release", "v0.1.0")]


def test_version_without_changelog_entry_fails() -> None:
    """No CHANGELOG entry for VERSION: the plan raises and creates nothing (AC-RT1.3)."""
    with pytest.raises(ValueError, match="0.3.0"):
        rt.plan(["0.2.0"], "0.3.0", set(), set(), of, "h")


def test_backfill_tags_every_missing_version_oldest_first_at_its_commit() -> None:
    """Missing versions are tagged in version order at the commit that set them (AC-RT2.1, AC-RT2.2)."""
    versions = ["0.15.0", "0.14.1", "0.14.0", "0.13.1", "0.13.0"]
    have = {"v0.13.0"}
    steps = rt.plan(versions, "0.15.0", have, have, of, "612cf77")
    assert [(s.tag, s.commit) for s in steps] == [
        ("v0.13.1", "065cfd0"),
        ("v0.14.0", "a41fedc"),
        ("v0.14.1", "4157abf"),
        ("v0.15.0", "612cf77"),
    ]


def test_only_the_highest_version_is_latest_and_runs_tests() -> None:
    """Only the highest version is marked latest and runs the full tests (AC-RT2.3)."""
    steps = rt.plan(["0.14.0", "0.13.1"], "0.14.0", set(), set(), of, "h")
    assert [s.latest for s in steps] == [False, True]
    assert [s.tests for s in steps] == [False, True]


def test_first_commit_finds_the_commit_that_set_a_version() -> None:
    """The first commit with the version in VERSION is found from the history (AC-RT2.2)."""
    log = [("a1", "0.1.0\n"), ("b2", "0.2.0\n"), ("c3", "0.2.0\n")]
    assert rt.first_commit("0.2.0", log) == "b2"
    with pytest.raises(ValueError):
        rt.first_commit("9.9.9", log)


def test_apply_creates_the_tag_through_the_rest_api_not_git_push(monkeypatch: pytest.MonkeyPatch) -> None:
    """The tag is made with `gh api git/refs`, not `git push`, then release.yml starts (AC-RT7.1)."""
    calls: list[tuple[str, ...]] = []
    monkeypatch.setattr(rt, "sh", lambda *a: calls.append(a) or "")
    rt.apply(rt.Step("tag", "v0.13.1", "065cfd0", False, False))
    assert calls[0][:3] == ("gh", "api", "repos/{owner}/{repo}/git/refs")
    assert "ref=refs/tags/v0.13.1" in calls[0] and "sha=065cfd0" in calls[0]
    assert calls[1][:4] == ("gh", "workflow", "run", "release.yml")
    assert not any(c[:2] == ("git", "push") for c in calls)


def test_sh_error_shows_the_command_output() -> None:
    """A failing command raises with its stderr, so the log says why (AC-RT7.2)."""
    with pytest.raises(RuntimeError, match="nope"):
        rt.sh("sh", "-c", "echo nope >&2; exit 3")


def test_three_missing_tags_are_made_oldest_first_only_the_last_is_latest() -> None:
    """v0.76.0 to v0.78.0 are tagged in order, each at its own commit (AC-TK1.2)."""
    versions = ["0.78.0", "0.77.0", "0.76.0", "0.75.1"]
    have = {"v0.75.1"}
    steps = rt.plan(versions, "0.78.0", have, have, of, "head")
    assert [(s.tag, s.commit, s.latest) for s in steps] == [
        ("v0.76.0", "c0.76.0", False),
        ("v0.77.0", "c0.77.0", False),
        ("v0.78.0", "head", True),
    ]


def test_a_skipped_version_is_tagged_at_the_commit_that_first_passed_it() -> None:
    """AC-TG1.1: a squash merge jumps 0.79.0 to 0.79.3; 0.79.1 and 0.79.2 take that commit, none is an error."""
    log = [("a1", "0.79.0\n"), ("b2", "0.79.3\n"), ("c3", "0.79.6\n")]
    assert rt.first_commit("0.79.1", log) == "b2"
    assert rt.first_commit("0.79.2", log) == "b2"
    assert rt.first_commit("0.79.3", log) == "b2"
    assert rt.first_commit("0.79.4", log) == "c3"
    with pytest.raises(ValueError):
        rt.first_commit("0.80.0", log)
