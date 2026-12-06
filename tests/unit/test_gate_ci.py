"""The close gate runs on pull requests and idle workflows end early (no network, no cost)."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "board"))
FLOWS = ROOT / ".github" / "workflows"


def load(name: str):  # type: ignore[no-untyped-def]
    """Import one script by file name."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "checks" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = load("gates")


def test_gate_checks_only_the_issues_the_pr_closes() -> None:
    """AC-X1.1: with a PR body, only the cards of the issues it closes are checked."""
    cards = [{"number": n} for n in (2, 65, 70)]
    assert [c["number"] for c in gate.scoped(cards, "Lead.\n\nCloses #65, fixes #70")] == [65, 70]
    assert gate.scoped(cards, "No issue here") == []


def test_close_gate_runs_on_pull_requests_inside_ci_with_the_board_token() -> None:
    """AC-X1.2: the close gate is a step of ci.yml on pull requests, skipped with a notice when the token is missing."""
    text = (FLOWS / "ci.yml").read_text()
    assert "pull_request:" in text and "scripts/checks/gates.py close --text" in text
    assert "secrets.BOARD_TOKEN" in text and "::notice::" in text


def test_queue_runs_last_in_ci_and_has_no_timer() -> None:
    """AC-X3.1: the queue is the last step of ci.yml on a ready PR; merge-queue.yml has no timer and no workflow_run."""
    text = (FLOWS / "ci.yml").read_text()
    assert text.index("scripts/checks/gates.py close") < text.index("scripts/board/merge_queue.py")
    assert (
        text.rstrip().splitlines()[-1].strip()
        == "run: python3 scripts/board/merge_queue.py --self ${{ github.event.pull_request.number }}"
    )
    queue = (FLOWS / "merge-queue.yml").read_text()
    assert "cron" not in queue and "workflow_run" not in queue


def test_ci_cancels_old_runs_and_skips_code_steps_on_text_edits() -> None:
    """AC-X3.2: ci.yml cancels superseded runs; install, lint, types and tests skip description edits."""
    text = (FLOWS / "ci.yml").read_text()
    assert "cancel-in-progress: true" in text
    assert "github.event.action != 'edited'" in text
