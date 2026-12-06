"""Tests and checks run only in the pre-push hook: the rule is stated and no skill says otherwise."""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
BY_HAND = re.compile(r"(?i)\brun\b[^.\n]*scripts/dev\.sh (test|check)")


def test_constitution_and_agents_state_the_rule() -> None:
    """AC-PP1.1: both files say tests run only in pre-push and never by hand before pushing."""
    for name in ("CONSTITUTION.md", "AGENTS.md"):
        text = (ROOT / name).read_text()
        assert "pre-push" in text and "Never run `scripts/dev.sh test` or `check` by hand before pushing" in text, name


def test_agents_step_5_no_longer_asks_for_a_manual_run() -> None:
    """AC-PP1.2: workflow step 5 of AGENTS.md is the rule, not an instruction to run test and check."""
    step = next(line for line in (ROOT / "AGENTS.md").read_text().splitlines() if line.startswith("5. "))
    assert "only in the pre-push hook" in step and "All green before you stop" not in step


def test_skills_do_not_tell_agents_to_run_test_or_check_first() -> None:
    """AC-PP1.3: deliver and close keep `commit often, push once` and never ask for a manual test or check run."""
    deliver = (ROOT / ".claude" / "skills" / "deliver" / "SKILL.md").read_text()
    assert "Push once" in deliver and "pre-push" in deliver
    for skill in ("deliver", "close"):
        text = (ROOT / ".claude" / "skills" / skill / "SKILL.md").read_text()
        bad = [ln for ln in text.splitlines() if BY_HAND.search(ln) and "Never run" not in ln]
        assert bad == [], (skill, bad)


def test_constitution_stays_within_900_words() -> None:
    """AC-PP1.4: the rule fits without raising the word cap."""
    assert len((ROOT / "CONSTITUTION.md").read_text().split()) <= 900
