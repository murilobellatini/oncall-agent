"""IncidentReport schema. Split of trust: the model writes the judgment fields,
the harness writes the facts (timeline, actions, status, escalation, meta)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any

from incident_agent.report import limits
from incident_agent.safety.severity import LEVELS as SEVERITIES
from incident_agent.words import RootCategory, values

CATEGORIES = values(RootCategory)
_S, _N, _A, _O = "STRING", "NUMBER", "ARRAY", "OBJECT"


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
    "do_now": {"type": _S, "description": f"one line, at most {limits.DO_NOW} characters"},
    "why_human": {"type": _S, "description": f"why a human is needed, at most {limits.WHY_HUMAN} characters"},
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
    for key, limit in (("summary", limits.WHAT_HAPPENED), ("why_human", limits.WHY_HUMAN), ("do_now", limits.DO_NOW)):
        if len(str(a.get(key) or "")) > limit:
            errs.append(f"{key} must be at most {limit} characters")
    raw = a.get("follow_ups")
    follow: list[Any] = raw if isinstance(raw, list) else []
    if len(follow) > limits.NEXT_STEPS_MAX:
        errs.append(f"follow_ups must have at most {limits.NEXT_STEPS_MAX} items")
    if any(len(str(f.get("item", ""))) > limits.NEXT_STEP for f in follow if isinstance(f, dict)):
        errs.append(f"each follow_ups item must be at most {limits.NEXT_STEP} characters")
    return errs
