"""The board sync moves only what the owner's rules allow (no network)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("sync_board", Path(__file__).parents[2] / "scripts" / "sync_board.py")
assert spec and spec.loader
sync_board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_board)


def test_go_with_open_pr_stays_in_go() -> None:
    """A card in Go whose pull request is still open stays in Go: Review means merged."""
    assert sync_board.next_move(sync_board.GO, True, ["OPEN"]) == (None, False)


def test_go_with_no_pr_stays_in_go() -> None:
    """A card in Go with no pull request, or only a closed one, stays in Go."""
    assert sync_board.next_move(sync_board.GO, True, []) == (None, False)
    assert sync_board.next_move(sync_board.GO, True, ["CLOSED"]) == (None, False)


def test_go_with_follow_up_open_and_merged_moves_to_review() -> None:
    """A merged pull request moves the card to Review even if a follow-up is open."""
    assert sync_board.next_move(sync_board.GO, True, ["MERGED", "OPEN"]) == (sync_board.REVIEW, False)


def test_go_with_merged_pr_moves_to_review() -> None:
    """A card in Go whose pull request is merged goes to Review, never straight to Done."""
    assert sync_board.next_move(sync_board.GO, False, ["MERGED"]) == (sync_board.REVIEW, False)


def test_done_with_open_issue_closes_it() -> None:
    """When the owner moves a card to Done, the agent closes the issue."""
    assert sync_board.next_move(sync_board.DONE, True, ["MERGED"]) == (None, True)


def test_never_moves_to_go_or_done() -> None:
    """Backlog and Review cards stay where the owner put them."""
    assert sync_board.next_move("Backlog", True, ["OPEN"]) == (None, False)
    assert sync_board.next_move(sync_board.REVIEW, False, ["MERGED"]) == (None, False)
