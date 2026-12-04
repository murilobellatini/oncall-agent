"""The model rule is written once in the constitution and in the skill pick-model: Opus gets at most 3 loops."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_constitution_caps_opus_at_three_loops() -> None:
    """The constitution names pick-model and the Opus cap of 3 loops."""
    text = (ROOT / "CONSTITUTION.md").read_text()
    assert "pick-model" in text
    assert "Opus agent gets at most 3 loops, then hands its plan to a smaller model" in text


def test_skill_caps_opus_at_three_loops() -> None:
    """The skill says to put the cap in the Opus agent's prompt and stop it at the third loop."""
    text = (ROOT / ".claude/skills/pick-model/SKILL.md").read_text()
    assert "at most 3 loops, then stop and report" in text
    assert "Opus 5." in text
    assert "hands it to a smaller model" in text
