"""Human-readable terminal rendering of an IncidentReport."""

from __future__ import annotations

import os
import sys

from incident_agent.report.schema import COLOURS, IncidentReport, Step, step_meaning


def _text(x: object) -> str:
    """Models sometimes return an object where a string is expected; show its values."""
    return " ".join(str(v) for v in x.values()) if isinstance(x, dict) else str(x)


def render(r: IncidentReport) -> str:
    """Render the report as plain text for the terminal."""
    rc = r.root_cause
    L = [
        f"=== INCIDENT REPORT {r.incident_id} ===",
        f"STATUS: {r.status}",
        f"SUMMARY: {r.summary}",
        f"ROOT CAUSE ({rc.get('category')}, confidence {rc.get('confidence')}): {rc.get('description')}",
        "EVIDENCE:",
    ]
    L += [f"  - [{e.get('source')}] {e.get('finding')}" for e in r.evidence]
    L.append("TIMELINE (UTC):")
    L += [f"  {t['time']}  {t['event']}" for t in r.timeline]
    L.append("ACTIONS:")
    L += [
        f"  - {a['time']} {a['action']}({a['args']}) -> {a['outcome']}"
        + ("" if a.get("verified_healthy") is None else f" | verified healthy: {a['verified_healthy']}")
        for a in r.actions
    ] or ["  (none)"]
    L.append("RULED OUT:")
    L += [f"  - {x.get('hypothesis')}: {x.get('why')}" for x in r.ruled_out] or ["  (none)"]
    L.append("RESIDUAL RISK:")
    L += [f"  - {_text(x)}" for x in r.residual_risk] or ["  (none)"]
    L.append("FOLLOW-UPS:")
    L += [f"  - [{f.get('priority')}] {f.get('item')} (owner: {f.get('owner')})" for f in r.follow_ups] or ["  (none)"]
    esc = r.escalation
    L.append(
        f"ESCALATION: paged={esc['paged']}" + (f" team={esc['team']} reason={esc['reason']}" if esc["paged"] else "")
    )
    L.append(f"META: {r.meta}")
    return "\n".join(L)


# Terminal colour functions (from term.py)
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
