"""Every move to Acceptance or Spec Review leaves an issue comment (no network)."""

import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "board"))
import sync_board as sb  # noqa: E402


def card(status: str, moved: str, last: str, state: str = "OPEN") -> dict:
    """Return a card with the time of its last move and of its last comment."""
    return {
        "number": 7,
        "status": status,
        "state": state,
        "comments": 1,
        "body": "",
        "moved_at": moved,
        "last_comment": last,
    }


def test_comment_missing_when_none_or_older_than_the_move() -> None:
    """AC-CM1.1: no comment, or one older than the move, is missing; a newer one is fine."""
    assert sb.comment_missing("", "2026-12-06T10:00:00Z")
    assert sb.comment_missing("2026-12-06T09:00:00Z", "2026-12-06T10:00:00Z")
    assert not sb.comment_missing("2026-12-06T10:00:01Z", "2026-12-06T10:00:00Z")


def test_gate_flags_acceptance_and_spec_review_without_a_fresh_comment() -> None:
    """AC-CM2.1: the close gate names a card moved to Acceptance or Spec Review without a comment after the move."""
    old, new = "2026-12-06T09:00:00Z", "2026-12-06T11:00:00Z"
    moved = "2026-12-06T10:00:00Z"
    assert any("without a comment" in p for p in sb.problems(card("Acceptance", moved, old)))
    assert any("without a comment" in p for p in sb.problems(card("Spec Review", moved, "")))
    assert not any("without a comment" in p for p in sb.problems(card("Acceptance", moved, new)))
    assert not any("without a comment" in p for p in sb.problems(card("In Development", moved, "")))


def test_gate_flags_a_closed_issue_without_a_fresh_comment() -> None:
    """AC-CM2.2: a closed issue whose last comment is older than the close is flagged too."""
    bad = sb.problems(card("Acceptance", "2026-12-06T10:00:00Z", "2026-12-06T09:00:00Z", "CLOSED"))
    assert any("without a comment" in p for p in bad)


def test_standard_comment_has_what_pr_and_owner_next() -> None:
    """AC-CM3.1: the automatic comment says what was done, links the PR and tells the owner what to do."""
    text = sb.standard_comment(["https://github.com/o/r/pull/9"])
    assert "https://github.com/o/r/pull/9" in text and "Acceptance" in text and "Done" in text


def test_sync_posts_the_comment_only_when_missing() -> None:
    """AC-CM3.2: moving to Acceptance posts the standard comment unless one came after the move."""
    calls: list[tuple[str, ...]] = []
    sb.comment_on_move(lambda *a: calls.append(a), 7, "2026-12-06T10:00:00Z", "", ["u"])
    sb.comment_on_move(lambda *a: calls.append(a), 7, "2026-12-06T10:00:00Z", "2026-12-06T10:05:00Z", ["u"])
    assert len(calls) == 1 and calls[0][:3] == ("issue", "comment", "7")


def test_skills_and_main_sync_carry_the_rule() -> None:
    """AC-CM4.1: skills close and board state the rule and point to the constitution; sync_board uses it."""
    for name in ("close", "board"):
        text = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text()
        assert "comment on every move" in text.lower() and "CONSTITUTION.md" in text
    assert "comment_on_move(" in (ROOT / "scripts" / "board" / "sync_board.py").read_text().split("def main")[1]
