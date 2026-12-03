"""Release tags and releases made from VERSION and the CHANGELOG (specs/releases/SPEC-v0.28.0.md RT1, RT2)."""

import importlib.util
from pathlib import Path

import pytest

path = Path(__file__).parents[2] / "scripts" / "release_tag.py"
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
