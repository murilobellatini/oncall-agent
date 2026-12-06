"""The gate passes only cards in In Development (no network)."""

import importlib.util
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts" / "board"))
from sync_board import ACCEPTANCE, BACKLOG, IN_DEVELOPMENT, SPEC_REVIEW, SPECIFICATION  # noqa: E402

spec = importlib.util.spec_from_file_location("gates", Path(__file__).parents[2] / "scripts" / "checks/gates.py")
assert spec and spec.loader
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def test_finds_closing_keywords_once() -> None:
    """Closes and Fixes are read, repeats dropped."""
    assert gate.closed_issues("Closes #40\nfixes #41 and closes #40") == [40, 41]


def test_card_in_development_passes() -> None:
    """A card in In Development raises no violation."""
    assert gate.violations([40], {40: IN_DEVELOPMENT}) == []


def test_backlog_card_fails() -> None:
    """A Backlog card is a violation naming its status."""
    assert "Backlog" in gate.violations([21], {21: "Backlog"})[0]


def test_acceptance_card_fails() -> None:
    """A card already in Acceptance cannot take another closing PR."""
    assert ACCEPTANCE in gate.violations([5], {5: ACCEPTANCE})[0]


def test_card_not_on_board_fails() -> None:
    """An issue with no card fails."""
    assert "not on the board" in gate.violations([9], {})[0]


def test_no_closing_issue_fails() -> None:
    """A PR that closes nothing fails."""
    assert gate.violations([], {})


def test_gh_failure_shows_exit_code_and_stderr(monkeypatch, capsys) -> None:  # type: ignore[no-untyped-def]
    """A failing gh call prints its exit code and stderr and returns 1, no traceback."""
    failed = subprocess.CompletedProcess([], 4, stdout="", stderr="bad credentials\n")
    monkeypatch.setattr(gate.subprocess, "run", lambda *a, **k: failed)
    assert gate.go_main(["--issue", "21"]) == 1
    assert "gh failed (exit 4): bad credentials" in capsys.readouterr().out


def test_draft_needs_specification_stage() -> None:
    """A draft PR passes for Specification, Spec Review or In Development, else fails (AC-R4.2)."""
    for ok in (SPECIFICATION, SPEC_REVIEW, IN_DEVELOPMENT):
        assert gate.violations([47], {47: ok}, draft=True) == []
    assert gate.violations([47], {47: BACKLOG}, draft=True)
    assert gate.violations([47], {47: ACCEPTANCE}, draft=True)


def test_ready_pr_still_needs_in_development() -> None:
    """A ready PR for a Spec Review card fails; a draft for it does not (AC-R4.1)."""
    assert gate.violations([47], {47: SPEC_REVIEW}, draft=False)
    assert not gate.violations([47], {47: SPEC_REVIEW}, draft=True)


def test_draft_flag_is_read_from_the_command_line(monkeypatch, capsys) -> None:  # type: ignore[no-untyped-def]
    """--draft switches the gate to the specification rule (AC-R4.1)."""
    monkeypatch.setattr(gate, "board_statuses", lambda: {47: SPEC_REVIEW})
    assert gate.go_main(["--issue", "47", "--draft"]) == 0
    assert gate.go_main(["--issue", "47"]) == 1
