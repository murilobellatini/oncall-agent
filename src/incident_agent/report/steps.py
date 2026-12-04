"""One typed step of a run: the names live here, once. The loop sets them, never the model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

# value in JSON -> plain words in the log and the deck legend
TYPES = {
    "reasoning": "reasoning",
    "action": "action",
    "observation": "observation",
    "guard_decision": "guard decision",
}
CATEGORIES = {"read": "read", "guarded_action": "guarded action", "failsafe": "failsafe"}


@dataclass
class Step:
    """A step: what it was (type), how risky its call was (category), the text and the tool (or None)."""

    n: int
    type: str
    category: str
    text: str
    tool: str | None = None
    final: bool = False  # the harness acts after the loop: logged as [final], not saved in JSON
    at: str = ""  # UTC HH:MM:SS from the simulated clock, written by the harness only (schema 3)

    def __post_init__(self) -> None:
        """Fail on purpose for a step without a valid type or category."""
        if self.type not in TYPES or self.category not in CATEGORIES:
            raise ValueError(f"invalid step type/category: {self.type!r}/{self.category!r}")

    def to_dict(self) -> dict[str, Any]:
        """The JSON form used in the report."""
        return {
            "n": self.n,
            "type": self.type,
            "category": self.category,
            "tool": self.tool,
            "text": self.text,
            "at": self.at,
        }

    def line(self) -> str:
        """The log line: [step NN] <type>, <category>: <text>."""
        label = "final" if self.final else f"step {self.n:02d}"
        return f"[{label}] {TYPES[self.type]}, {CATEGORIES[self.category]}: {self.text}"
