"""Writing limits and the writing rule in the prompt (AC-JW1, AC-JW4)."""

from incident_agent.core.prompts import SYSTEM
from incident_agent.journey.checks import writing_problems
from incident_agent.llm.scripted import SCRIPTS
from incident_agent.report import limits


def test_every_case_stays_within_its_limits(run):
    """AC-JW1: summary, why a human, do-now and next steps are within the limits, for every case."""
    for name in SCRIPTS:
        rep, _, _ = run(name)
        assert writing_problems(rep) == [], name


def test_one_module_holds_the_limits():
    """AC-JW1: the numbers of the spec live in `report/limits.py`."""
    assert (limits.WHAT_HAPPENED, limits.WHAT_AGENT_DID, limits.WHY_HUMAN) == (280, 280, 200)
    assert (limits.NEXT_STEP, limits.NEXT_STEPS_MAX, limits.DO_NOW) == (100, 5, 100)
    assert (limits.ISSUE_TITLE_WORDS, limits.EMAIL_SUBJECT, limits.EMAIL_BULLETS) == (6, 60, 3)


def test_one_character_over_fails(run):
    """AC-JW1: a text one character over its limit is reported."""
    rep, _, _ = run("clean")
    rep.summary = "x" * (limits.WHAT_HAPPENED + 1)
    assert any("summary" in p for p in writing_problems(rep))
    rep.summary = "x" * limits.WHAT_HAPPENED
    assert writing_problems(rep) == []
    rep.follow_ups = [{"item": "a", "owner": "o", "priority": "P1"}] * (limits.NEXT_STEPS_MAX + 1)
    assert any("next steps" in p for p in writing_problems(rep))


def test_prompt_states_the_rule_and_the_limits():
    """AC-JW4: the agent prompt names the short style and every limit; removing either fails here."""
    assert "short" in SYSTEM.lower() and "lead" in SYSTEM.lower()
    for n in (limits.WHAT_HAPPENED, limits.WHY_HUMAN, limits.NEXT_STEP, limits.NEXT_STEPS_MAX, limits.DO_NOW):
        assert str(n) in SYSTEM
