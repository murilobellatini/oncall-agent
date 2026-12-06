"""IncidentReport schema. Split of trust: the model writes the judgment fields,
the harness writes the facts (timeline, actions, status, escalation, meta).

Also includes: writing limits (from limits.py), step types (from steps.py), and report colours (from palette.py).
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field, fields
from typing import Any

from incident_agent.safety.severity import LEVELS as SEVERITIES
from incident_agent.words import RootCategory, StepCategory, StepType, values

CATEGORIES = values(RootCategory)

# Writing limits (from limits.py)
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

# Step type and category names (from steps.py)
TYPES = {
    StepType.REASONING: "reasoning",
    StepType.ACTION: "action",
    StepType.OBSERVATION: "observation",
    StepType.GUARD_DECISION: "guard decision",
}
STEP_CATEGORIES = {
    StepCategory.READ: "read",
    StepCategory.GUARDED_ACTION: "guarded action",
    StepCategory.FAILSAFE: "failsafe",
}

# Report colour palette (from palette.py)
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
_S, _N, _A, _O = "STRING", "NUMBER", "ARRAY", "OBJECT"


def rule_text() -> str:
    """The writing rule as the agent's prompt states it."""
    return (
        "Writing style: short. Each text starts with one lead sentence, plain words, no filler. "
        f"Limits in characters: summary {WHAT_HAPPENED}, why_human {WHY_HUMAN}, do_now {DO_NOW}, "
        f"each follow-up item {NEXT_STEP}, at most {NEXT_STEPS_MAX} follow-ups."
    )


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
        return f"[{label}] {TYPES[StepType(self.type)]}, {STEP_CATEGORIES[StepCategory(self.category)]}: {self.text}"


def _obj(**props: dict[str, Any]) -> dict[str, Any]:
    """A function-declaration object schema whose properties are all required."""
    return {"type": _O, "properties": props, "required": list(props)}


SUBMIT_REPORT_SPEC: dict[str, Any] = {
    "name": "submit_report",
    "description": "Finish the investigation. Call once, after verifying the outcome of any action you took.",
    "parameters": _obj(
        summary={"type": _S},
        agent_believes_resolved={"type": "BOOLEAN"},
        root_cause=_obj(
            description={"type": _S},
            culprit_service={"type": _S},
            category={"type": _S, "description": "one of " + ", ".join(CATEGORIES)},
            confidence={"type": _N, "description": "0.0 to 1.0, calibrated"},
        ),
        evidence={"type": _A, "items": _obj(source={"type": _S}, finding={"type": _S})},
        ruled_out={"type": _A, "items": _obj(hypothesis={"type": _S}, why={"type": _S})},
        residual_risk={"type": _A, "items": {"type": _S}},
        follow_ups={
            "type": _A,
            "items": _obj(item={"type": _S}, owner={"type": _S}, priority={"type": _S, "description": "P1, P2 or P3"}),
        },
    ),
}
# proposed by the model, all optional: the harness clamps severity and fills the rest (schema 3)
SUBMIT_REPORT_SPEC["parameters"]["properties"] |= {
    "severity": {"type": _S, "description": "one of " + ", ".join(SEVERITIES)},
    "do_now": {"type": _S, "description": f"one line, at most {DO_NOW} characters"},
    "why_human": {"type": _S, "description": f"why a human is needed, at most {WHY_HUMAN} characters"},
}


@dataclass
class IncidentReport:
    """The saved report. Its parts stay dicts and lists: that is the JSON form on disk (the contract).

    The harness builds them from the dataclasses in `report/parts.py` and `report/steps.py`.
    """

    incident_id: str
    status: str  # RESOLVED | ESCALATED (decided by the harness, never by the model)
    summary: str
    root_cause: dict[str, Any]
    evidence: list[dict[str, Any]]
    timeline: list[dict[str, Any]]
    actions: list[dict[str, Any]]
    ruled_out: list[dict[str, Any]]
    residual_risk: list[str]
    follow_ups: list[dict[str, Any]]
    escalation: dict[str, Any]
    meta: dict[str, Any] = field(default_factory=dict)
    steps: list[dict[str, Any]] = field(default_factory=list)  # typed steps, set by the harness like timeline
    metrics: list[dict[str, Any]] = field(default_factory=list)  # alert metrics, set by the harness from the sim
    severity: str = ""  # schema 3: the model proposes, the harness clamps
    do_now: str = ""  # one line; the harness fills it from the first P1 follow-up when empty
    why_human: str = ""  # shown only when paged
    next_update: str = ""  # harness: detection plus 30 minutes when paged, empty when resolved
    blocker: str = ""  # harness: tool and outcome of the last failed action, empty when none failed

    def to_dict(self) -> dict[str, Any]:
        """The report as the plain dict that is saved to JSON."""
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> IncidentReport:
        """Load a saved report; an old one without steps or metrics loads with them empty."""
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in names})


def validate_agent_fields(a: dict[str, Any]) -> list[str]:
    """Return a list of problems with the model-written part of the report."""
    errs: list[str] = []
    if not isinstance(a.get("summary"), str) or not a["summary"].strip():
        errs.append("summary must be a non-empty string")
    rc = a.get("root_cause")
    if not isinstance(rc, dict):
        errs.append("root_cause must be an object")
    else:
        if rc.get("category") not in CATEGORIES:
            errs.append(f"root_cause.category must be one of {CATEGORIES}")
        conf = rc.get("confidence")
        if not isinstance(conf, (int, float)) or not 0 <= conf <= 1:
            errs.append("root_cause.confidence must be a number in [0, 1]")
        if not rc.get("description"):
            errs.append("root_cause.description is required")
    if not a.get("evidence"):
        errs.append("evidence needs at least one item (source, finding)")
    for key in ("ruled_out", "residual_risk", "follow_ups"):
        if not isinstance(a.get(key), list):
            errs.append(f"{key} must be a list (may be empty)")
    return errs + _limit_errors(a)


def _limit_errors(a: dict[str, Any]) -> list[str]:
    """Problems with severity and the writing limits; the model reads them and writes again."""
    errs = []
    if a.get("severity") not in (None, "", *SEVERITIES):
        errs.append(f"severity must be one of {SEVERITIES}")
    for key, limit in (("summary", WHAT_HAPPENED), ("why_human", WHY_HUMAN), ("do_now", DO_NOW)):
        if len(str(a.get(key) or "")) > limit:
            errs.append(f"{key} must be at most {limit} characters")
    raw = a.get("follow_ups")
    follow: list[Any] = raw if isinstance(raw, list) else []
    if len(follow) > NEXT_STEPS_MAX:
        errs.append(f"follow_ups must have at most {NEXT_STEPS_MAX} items")
    if any(len(str(f.get("item", ""))) > NEXT_STEP for f in follow if isinstance(f, dict)):
        errs.append(f"each follow_ups item must be at most {NEXT_STEP} characters")
    return errs
