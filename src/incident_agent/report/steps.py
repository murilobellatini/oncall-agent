"""One typed step of a run: the names live here, once. The loop sets them, never the model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from incident_agent.words import StepCategory, StepType

# value in JSON -> plain words in the log and the deck legend
TYPES = {
    StepType.REASONING: "reasoning",
    StepType.ACTION: "action",
    StepType.OBSERVATION: "observation",
    StepType.GUARD_DECISION: "guard decision",
}
CATEGORIES = {
    StepCategory.READ: "read",
    StepCategory.GUARDED_ACTION: "guarded action",
    StepCategory.FAILSAFE: "failsafe",
}


@dataclass
class Step:
    """A step: what it was (type), how risky its call was (category), the text and the tool (or None)."""

    n: int
    type: StepType | str
    category: StepCategory | str
    text: str
    tool: str | None = None
    final: bool = False  # the harness acts after the loop: logged as [final], not saved in JSON
    at: str = ""  # UTC HH:MM:SS from the simulated clock, written by the harness only (schema 3)

    def __post_init__(self) -> None:
        """Turn type and category into their enums; fail on purpose for a word that is not one."""
        try:
            self.type, self.category = StepType(self.type), StepCategory(self.category)
        except ValueError:
            raise ValueError(f"invalid step type/category: {self.type!r}/{self.category!r}") from None

    def to_dict(self) -> dict[str, Any]:
        """The JSON form used in the report."""
        return {
            "n": self.n,
            "type": str(self.type),
            "category": str(self.category),
            "tool": self.tool,
            "text": self.text,
            "at": self.at,
        }

    def line(self) -> str:
        """The log line: [step NN] <type>, <category>: <text>."""
        label = "final" if self.final else f"step {self.n:02d}"
        return f"[{label}] {TYPES[StepType(self.type)]}, {CATEGORIES[StepCategory(self.category)]}: {self.text}"
