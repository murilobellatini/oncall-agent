"""The Go gate decision must pass only cards in Go (no network)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_go_gate", Path(__file__).parents[2] / "scripts" / "check_go_gate.py"
)
assert spec and spec.loader
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

GO = "Go (Claude works)"


def test_finds_closing_keywords_once() -> None:
    """Closes and Fixes are read, repeats dropped."""
    assert gate.closed_issues("Closes #40\nfixes #41 and closes #40") == [40, 41]


def test_card_in_go_passes() -> None:
    """A card in Go raises no violation."""
    assert gate.violations([40], {40: GO}) == []


def test_backlog_card_fails() -> None:
    """A Backlog card is a violation naming its status."""
    assert "Backlog" in gate.violations([21], {21: "Backlog"})[0]


def test_card_not_on_board_fails() -> None:
    """An issue with no card fails."""
    assert "not on the board" in gate.violations([9], {})[0]


def test_no_closing_issue_fails() -> None:
    """A PR that closes nothing fails."""
    assert gate.violations([], {})
