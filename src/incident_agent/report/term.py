"""Terminal colours for the run log, from the report palette so the log, the report and the deck agree.

Colour only on a terminal, never with NO_COLOR (FORCE_COLOR=1 forces it, like scripts/lib/ui.sh).
"""

from __future__ import annotations

import os
import sys

from incident_agent.report.palette import COLOURS, step_meaning
from incident_agent.report.steps import Step

DIM = "\x1b[2m"
OFF = "\x1b[0m"
# what each colour means in the run log; "unverified" is a harness-forced step nobody checked (dim)
LEGEND = (
    ("reasoning", "reasoning"),
    ("action", "action"),
    ("observation", "observation"),
    ("guard", "guard decision"),
    ("success", "ok"),
    ("failure", "blocked"),
)


def use_colour() -> bool:
    """True on a terminal without NO_COLOR, or when FORCE_COLOR is set."""
    if os.environ.get("NO_COLOR"):
        return False
    return bool(os.environ.get("FORCE_COLOR")) or sys.stdout.isatty()


def rgb(meaning: str) -> str:
    """The truecolor escape of a palette meaning."""
    h = COLOURS[meaning].lstrip("#")
    return "\x1b[38;2;{};{};{}m".format(*(int(h[i : i + 2], 16) for i in (0, 2, 4)))


def meaning_of(step: Step) -> str:
    """Palette meaning of a step: failure, success (a healthy check), or its type."""
    if step.type == "observation" and step.text.startswith("verify healthy=True"):
        return "success"
    return step_meaning(step.to_dict())


def paint(step: Step, line: str) -> str:
    """Colour a step line by type and outcome; failsafe steps (unverified) are dim. Plain when colour is off."""
    if not use_colour():
        return line
    mark = DIM if step.category == "failsafe" else rgb(meaning_of(step))
    return f"{mark}{line}{OFF}"


def legend() -> str:
    """One line naming each colour, painted the same way."""
    if not use_colour():
        return "legend: " + ", ".join(word for _, word in LEGEND) + ", unverified"
    parts = [f"{rgb(m)}{word}{OFF}" for m, word in LEGEND]
    return "legend: " + ", ".join([*parts, f"{DIM}unverified{OFF}"])
