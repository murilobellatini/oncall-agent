"""The colours of a report, defined once. The deck (docs/slides.css) must use the same values."""

from __future__ import annotations

import re
from typing import Any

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
NEUTRALS = {"bg": "#07142a", "card": "#0f2547", "line": "#24406b", "ink": "#f2f6fc"}
STEP_MEANING = {"reasoning": "reasoning", "action": "action", "observation": "observation", "guard_decision": "guard"}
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
    if step["type"] == "guard_decision" and text.startswith("denied"):
        return "failure"
    return STEP_MEANING[step["type"]]


def css_vars() -> str:
    """The `:root` block of CSS variables for the report page."""
    pairs = {**NEUTRALS, **COLOURS}
    return ":root{" + ";".join(f"--{k}:{v}" for k, v in pairs.items()) + "}"
