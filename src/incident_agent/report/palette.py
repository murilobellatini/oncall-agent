"""The colours of a report, defined once. The deck (docs/site/deck.css) must use the same values."""

from __future__ import annotations

import re
from typing import Any

from incident_agent.words import StepType

# meaning -> colour: red failures, denied actions and ESCALATED; amber guard decisions; green success and
# RESOLVED; blue reasoning; violet the action circle; grey plain observations
COLOURS = {
    "failure": "#ff7b72",
    "guard": "#e3b341",
    "success": "#4cd08a",
    "reasoning": "#5ab0ff",
    "action": "#b392f0",
    "observation": "#9db5d4",
}
# the report page is light: neutrals, then per meaning a readable text colour (INK) and a soft tint (SOFT)
NEUTRALS = {
    "bg": "#f4f6fa",
    "card": "#ffffff",
    "line": "#e2e7f0",
    "ink": "#0f1b33",
    "mute": "#5b6b86",
    "track": "#edf0f6",
}
INK = {
    "failure": "#c4281c",
    "guard": "#a85d00",
    "success": "#127a55",
    "reasoning": "#1f5eff",
    "action": "#6d3fd1",
    "observation": "#5b6b86",
}
SOFT = {
    "failure": "#fdecea",
    "guard": "#fff3df",
    "success": "#e4f5ee",
    "reasoning": "#e8efff",
    "action": "#efe9fb",
    "observation": "#edf0f6",
}
STEP_MEANING = {
    StepType.REASONING: "reasoning",
    StepType.ACTION: "action",
    StepType.OBSERVATION: "observation",
    StepType.GUARD_DECISION: "guard",
}
# the deck's CSS variable -> the meaning it must equal
DECK_VARS = {
    "--ok": "success",
    "--warn": "guard",
    "--bad": "failure",
    "--acc": "reasoning",
    "--vio": "action",
    "--mute": "observation",
}
FAILED = re.compile(r"^(ERROR|BAD ARGUMENTS|verify healthy=False)")


def step_meaning(step: dict[str, Any]) -> str:
    """The meaning (colour name) of one typed step: a failed observation or a denied guard decision is a failure."""
    text = step.get("text", "")
    if step["type"] == "observation" and FAILED.match(text):
        return "failure"
    if step["type"] == StepType.GUARD_DECISION and text.startswith("denied"):
        return "failure"
    return STEP_MEANING[step["type"]]


def css_vars() -> str:
    """The `:root` block of CSS variables for the report page."""
    pairs = {**NEUTRALS, **COLOURS}
    pairs |= {f"{k}-ink": v for k, v in INK.items()} | {f"{k}-soft": v for k, v in SOFT.items()}
    return ":root{" + ";".join(f"--{k}:{v}" for k, v in pairs.items()) + "}"
