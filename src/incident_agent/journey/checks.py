"""Rule checks on a finished report: writing limits and order of steps. Each returns problems, empty when ok."""

from __future__ import annotations

from incident_agent.report import limits
from incident_agent.report.schema import IncidentReport


def writing_problems(r: IncidentReport) -> list[str]:
    """AC-JW1: every text field within its limit (characters), at most five next steps."""
    out = []
    for name, text, limit in (
        ("summary", r.summary, limits.WHAT_HAPPENED),
        ("why_human", r.why_human, limits.WHY_HUMAN),
        ("do_now", r.do_now, limits.DO_NOW),
    ):
        if len(text) > limit:
            out.append(f"{name} has {len(text)} characters, limit {limit}")
    if len(r.follow_ups) > limits.NEXT_STEPS_MAX:
        out.append(f"{len(r.follow_ups)} next steps, limit {limits.NEXT_STEPS_MAX}")
    out += [
        f"next step {i} has {len(str(f.get('item')))} characters, limit {limits.NEXT_STEP}"
        for i, f in enumerate(r.follow_ups, 1)
        if len(str(f.get("item"))) > limits.NEXT_STEP
    ]
    return out


def order_problems(r: IncidentReport) -> list[str]:
    """AC-JO3: times never go backwards; an action has reasoning before it in its step, an observation an action."""
    out: list[str] = []
    last = ""
    seen: dict[int, set[str]] = {}
    for s in r.steps:
        at = s.get("at", "")
        if at and last and at < last:
            out.append(f"step {s['n']}: time goes backwards ({at} after {last})")
        last = at or last
        kinds = seen.setdefault(s["n"], set())
        if s["type"] == "action" and "reasoning" not in kinds and s["category"] != "failsafe":
            out.append(f"step {s['n']}: action with no reasoning before it")
        if s["type"] == "observation" and "action" not in kinds:
            out.append(f"step {s['n']}: observation with no action before it")
        kinds.add(s["type"])
    return out
