"""The writing limits of every text a run produces: one place, so the prompt, the checks and the templates agree."""

from __future__ import annotations

WHAT_HAPPENED = 280  # characters, the report summary
WHAT_AGENT_DID = 280  # characters, the generated list of actions
WHY_HUMAN = 200  # characters
NEXT_STEP = 100  # characters each
NEXT_STEPS_MAX = 5
DO_NOW = 100  # characters
ISSUE_TITLE_WORDS = 6
EMAIL_SUBJECT = 60  # characters
EMAIL_BULLETS = 3
# words that add length and no information; the issue text must not hold them (AC-JW5)
FILLER = ("basically", "actually", "simply", "just", "very", "really", "obviously", "kindly", "please note")


def rule_text() -> str:
    """The writing rule as the agent's prompt states it."""
    return (
        "Writing style: short. Each text starts with one lead sentence, plain words, no filler. "
        f"Limits in characters: summary {WHAT_HAPPENED}, why_human {WHY_HUMAN}, do_now {DO_NOW}, "
        f"each follow-up item {NEXT_STEP}, at most {NEXT_STEPS_MAX} follow-ups."
    )
