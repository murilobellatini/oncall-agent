"""The board sync moves only what the owner's rules allow (no network)."""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts" / "board"))
from sync_board import ACCEPTANCE, DONE, IN_DEVELOPMENT  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "sync_board", Path(__file__).parents[2] / "scripts" / "board/sync_board.py"
)
assert spec and spec.loader
sync_board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_board)


def test_in_development_with_open_pr_stays() -> None:
    """A card in In Development whose pull request is still open stays in In Development: Acceptance means merged."""
    assert sync_board.next_move(IN_DEVELOPMENT, True, ["OPEN"]) == (None, False)


def test_in_development_with_no_pr_stays() -> None:
    """A card in In Development with no pull request, or only a closed one, stays in In Development."""
    assert sync_board.next_move(IN_DEVELOPMENT, True, []) == (None, False)
    assert sync_board.next_move(IN_DEVELOPMENT, True, ["CLOSED"]) == (None, False)


def test_in_development_with_follow_up_open_and_merged_moves_to_acceptance() -> None:
    """A merged pull request moves the card to Acceptance even if a follow-up is open."""
    assert sync_board.next_move(IN_DEVELOPMENT, True, ["MERGED", "OPEN"]) == (ACCEPTANCE, False)


def test_in_development_with_merged_pr_moves_to_acceptance() -> None:
    """A card in In Development whose pull request is merged goes to Acceptance, never straight to Done."""
    assert sync_board.next_move(IN_DEVELOPMENT, False, ["MERGED"]) == (ACCEPTANCE, False)


def test_done_with_open_issue_closes_it() -> None:
    """When the owner moves a card to Done, the agent closes the issue."""
    assert sync_board.next_move(DONE, True, ["MERGED"]) == (None, True)


def test_never_moves_to_in_development_or_done() -> None:
    """Backlog and Acceptance cards stay where the owner put them."""
    assert sync_board.next_move("Backlog", True, ["OPEN"]) == (None, False)
    assert sync_board.next_move(ACCEPTANCE, False, ["MERGED"]) == (None, False)


def test_specification_and_spec_review_stay() -> None:
    """The agent moves Specification to Spec Review by hand, never the sync."""
    assert sync_board.next_move("Specification", True, ["MERGED"]) == (None, False)
    assert sync_board.next_move("Spec Review", True, ["MERGED"]) == (None, False)


def test_closed_outside_acceptance_moves_to_acceptance() -> None:
    """AC-G1.3: a closed issue whose card is not in Acceptance or Done moves to Acceptance."""
    assert sync_board.next_move("Backlog", False, []) == (ACCEPTANCE, False)
    assert sync_board.next_move("In Development", False, []) == (ACCEPTANCE, False)
    assert sync_board.next_move(DONE, False, []) == (None, False)


def test_unticked_agent_items_block_acceptance() -> None:
    """AC-G3.2: a card with unticked agent items does not move to Acceptance."""
    assert sync_board.next_move(IN_DEVELOPMENT, True, ["MERGED"], agent_open=1) == (None, False)
    assert sync_board.next_move("Backlog", False, [], agent_open=2) == (None, False)


def test_old_merged_pr_does_not_count_for_a_card_sent_back() -> None:
    """AC-SB1.1, AC-SB1.2: an old merged PR is ignored, a newer one counts."""
    old = {"state": "MERGED", "mergedAt": "2026-12-04T10:00:00Z"}
    new = {"state": "MERGED", "mergedAt": "2026-12-04T14:00:00Z"}
    moved = "2026-12-04T12:00:00Z"
    assert sync_board.current_round_states([old], moved) == []
    assert sync_board.next_move(IN_DEVELOPMENT, True, sync_board.current_round_states([old], moved)) == (None, False)
    assert sync_board.next_move(IN_DEVELOPMENT, True, sync_board.current_round_states([old, new], moved)) == (
        ACCEPTANCE,
        False,
    )


def test_card_with_no_earlier_round_is_unchanged() -> None:
    """AC-SB1.3: a PR merged after the card entered In Development, or no move time, counts as before."""
    pr = {"state": "MERGED", "mergedAt": "2026-12-04T14:00:00Z"}
    assert sync_board.current_round_states([pr], "2026-12-04T12:00:00Z") == ["MERGED"]
    assert sync_board.current_round_states([pr], "") == ["MERGED"]


def test_closed_issue_the_owner_moved_after_closing_stays() -> None:
    """AC-SB1.4: a closed issue outside Acceptance and Done stays when the owner moved the card after the close."""
    assert sync_board.next_move(IN_DEVELOPMENT, False, [], owner_moved_after_close=True) == (None, False)
    assert sync_board.next_move(IN_DEVELOPMENT, False, []) == (ACCEPTANCE, False)
