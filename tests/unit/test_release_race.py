"""The remote release check waits for the releases the same run just started (mocked gh, no network)."""

import importlib.util
from pathlib import Path

path = Path(__file__).parents[2] / "scripts" / "ci" / "releases.py"
spec = importlib.util.spec_from_file_location("releases_race", path)
assert spec and spec.loader
rel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rel)

VERSIONS = ["0.2.0", "0.1.0"]
TAGS = {"v0.1.0", "v0.2.0"}


def test_release_that_appears_while_waiting_passes() -> None:
    """AC-RC1.1: a tag whose release is still being built is polled until it exists."""
    answers = iter([set(), set(), TAGS])
    slept: list[int] = []
    got = rel.await_releases(VERSIONS, "0.3.0", TAGS, lambda: next(answers), slept.append, tries=5, delay=15)
    assert got == TAGS and slept == [15, 15]


def test_nothing_pending_does_not_wait() -> None:
    """AC-RC1.1: when every release exists the check does not sleep."""
    slept: list[int] = []
    rel.await_releases(VERSIONS, "0.3.0", TAGS, lambda: {"v0.1.0", "v0.2.0"}, slept.append, tries=5, delay=15)
    assert slept == []


def test_release_that_never_appears_fails_with_a_clear_message(capsys) -> None:  # type: ignore[no-untyped-def]
    """AC-RC1.2: after the bounded wait the problem is reported and the message says how long it waited."""
    slept: list[int] = []
    got = rel.await_releases(VERSIONS, "0.3.0", TAGS, set, slept.append, tries=3, delay=10)
    assert got == set() and len(slept) == 3
    assert "still missing after 30 s" in capsys.readouterr().out
    assert (
        rel.remote_problems(VERSIONS, "0.3.0", TAGS, got)
        == [
            "releases: v0.2.0 has no release",
            "releases: v0.1.0 has no release",
        ][::-1]
    )


def test_a_missing_tag_is_not_waited_for() -> None:
    """AC-RC1.3: only releases of tags that exist are polled; a missing tag fails at once."""
    slept: list[int] = []
    rel.await_releases(VERSIONS, "0.3.0", {"v0.1.0"}, lambda: {"v0.1.0"}, slept.append, tries=5, delay=15)
    assert slept == []
