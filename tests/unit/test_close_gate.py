"""The close gate catches closed issues outside Acceptance, missing reasons and unticked checks (no network)."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "board"))
spec = importlib.util.spec_from_file_location("close_gate", ROOT / "scripts" / "board/sync_board.py")
assert spec and spec.loader
close_gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(close_gate)

BODY = (
    "Lead.\n\n**Check before closing**\n- [x] Done thing\n- [ ] Agent thing\n- [ ] Owner thing (owner)\n\n"
    "PRD line\n- [ ] not a check\n"
)


def card(status: str, state: str = "CLOSED", comments: int = 1, body: str = "") -> dict:
    """Build one card as the check reads it."""
    return {"number": 62, "status": status, "state": state, "comments": comments, "body": body}


def test_closed_outside_acceptance_is_reported() -> None:
    """AC-G1.1: a closed issue whose card is not in Acceptance or Done is reported."""
    for status in ("Backlog", "Specification", "Spec Review", "In Development"):
        assert any("expected Acceptance or Done" in p for p in close_gate.problems(card(status)))


def test_closed_in_acceptance_or_done_is_fine() -> None:
    """AC-G1.2: Acceptance and Done are the right places for a closed issue."""
    assert close_gate.problems(card("Acceptance")) == []
    assert close_gate.problems(card("Done", comments=0)) == []


def test_closed_without_comment_is_reported() -> None:
    """AC-G2.1: a closed issue with no comment and a card not in Done has no reason."""
    assert any("without a reason comment" in p for p in close_gate.problems(card("Acceptance", comments=0)))


def test_closed_with_comment_is_not_reported() -> None:
    """AC-G2.2: one comment is the reason."""
    assert not any("reason" in p for p in close_gate.problems(card("Acceptance", comments=1)))


def test_unticked_items_split_agent_and_owner() -> None:
    """AC-G3.1: only unticked items under Check before closing count; (owner) marks the owner's."""
    assert close_gate.unticked(BODY) == (["Agent thing"], ["Owner thing (owner)"])
    assert close_gate.unticked("no checks here") == ([], [])


def test_acceptance_with_agent_items_is_reported() -> None:
    """AC-G3.3: a card in Acceptance with unticked agent items fails; owner items do not."""
    assert any("unticked" in p for p in close_gate.problems(card("Acceptance", body=BODY)))
    only_owner = "**Check before closing**\n- [ ] Look (owner)\n"
    assert close_gate.problems(card("Acceptance", body=only_owner)) == []
    assert close_gate.owner_items(card("Acceptance", body=only_owner)) == ["Look (owner)"]


def test_one_rule_in_constitution() -> None:
    """AC-G4.1: the rule appears once, has a map row, and the file stays within 900 words."""
    text = (ROOT / "CONSTITUTION.md").read_text()
    assert text.count("**Close only via Acceptance:**") == 1
    assert "gates.py close" in text
    assert len(text.split()) <= 900


def test_close_skill_points_to_constitution() -> None:
    """AC-G4.2: the skill refers to the constitution and asks for a reason and the ticks first."""
    skill = (ROOT / ".claude" / "skills" / "close" / "SKILL.md").read_text()
    assert "Close only via Acceptance" in skill
    assert "reason" in skill and "Tick" in skill
