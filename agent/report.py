"""IncidentReport schema. Split of trust: the model writes the judgment fields,
the harness writes the facts (timeline, actions, status, escalation, meta)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

CATEGORIES = ("bad_deploy", "resource_exhaustion", "dependency_failure", "capacity", "config_change", "unknown")
_S, _N, _A, _O = "STRING", "NUMBER", "ARRAY", "OBJECT"


def _obj(**props: dict) -> dict:
    return {"type": _O, "properties": props, "required": list(props)}


SUBMIT_REPORT_SPEC = {
    "name": "submit_report",
    "description": "Finish the investigation. Call once, after verifying the outcome of any action you took.",
    "parameters": _obj(
        summary={"type": _S},
        agent_believes_resolved={"type": "BOOLEAN"},
        root_cause=_obj(description={"type": _S}, culprit_service={"type": _S},
                        category={"type": _S, "description": "one of " + ", ".join(CATEGORIES)},
                        confidence={"type": _N, "description": "0.0 to 1.0, calibrated"}),
        evidence={"type": _A, "items": _obj(source={"type": _S}, finding={"type": _S})},
        ruled_out={"type": _A, "items": _obj(hypothesis={"type": _S}, why={"type": _S})},
        residual_risk={"type": _A, "items": {"type": _S}},
        follow_ups={"type": _A, "items": _obj(item={"type": _S}, owner={"type": _S},
                                              priority={"type": _S, "description": "P1, P2 or P3"})},
    ),
}


@dataclass
class IncidentReport:
    incident_id: str
    status: str  # RESOLVED | ESCALATED (decided by the harness, never by the model)
    summary: str
    root_cause: dict
    evidence: list[dict]
    timeline: list[dict]
    actions: list[dict]
    ruled_out: list[dict]
    residual_risk: list[str]
    follow_ups: list[dict]
    escalation: dict
    meta: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def validate_agent_fields(a: dict) -> list[str]:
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
    return errs


def render(r: IncidentReport) -> str:
    """Human-readable report for the terminal."""
    rc = r.root_cause
    L = [f"=== INCIDENT REPORT {r.incident_id} ===", f"STATUS: {r.status}", f"SUMMARY: {r.summary}",
         f"ROOT CAUSE ({rc.get('category')}, confidence {rc.get('confidence')}): {rc.get('description')}",
         "EVIDENCE:"]
    L += [f"  - [{e['source']}] {e['finding']}" for e in r.evidence]
    L.append("TIMELINE (UTC):")
    L += [f"  {t['time']}  {t['event']}" for t in r.timeline]
    L.append("ACTIONS:")
    L += [f"  - {a['time']} {a['action']}({a['args']}) -> {a['outcome']}"
          + ("" if a.get("verified_healthy") is None else f" | verified healthy: {a['verified_healthy']}")
          for a in r.actions] or ["  (none)"]
    L.append("RULED OUT:")
    L += [f"  - {x['hypothesis']}: {x['why']}" for x in r.ruled_out] or ["  (none)"]
    L.append("RESIDUAL RISK:")
    L += [f"  - {x}" for x in r.residual_risk] or ["  (none)"]
    L.append("FOLLOW-UPS:")
    L += [f"  - [{f.get('priority')}] {f.get('item')} (owner: {f.get('owner')})" for f in r.follow_ups] or ["  (none)"]
    esc = r.escalation
    L.append(f"ESCALATION: paged={esc['paged']}" + (f" team={esc['team']} reason={esc['reason']}" if esc["paged"] else ""))
    L.append(f"META: {r.meta}")
    return "\n".join(L)
