"""Severity: the model proposes, the harness clamps. Rules live here, never only in a prompt."""

from __future__ import annotations

from incident_agent.words import Severity, Status, values

LEVELS = values(Severity)


def clamp_severity(proposed: str, status: str, critical_ok: bool) -> str:
    """Escalated is at least High; resolved is at most Medium; Critical needs `critical_ok`.

    `critical_ok` is true when 2 or more services still alert with no verified mitigation, or data was lost.
    An empty or unknown proposal gets the default of the status: Critical (if allowed) or High, or Low.
    """
    if proposed not in LEVELS:
        default = Severity.CRITICAL if critical_ok else Severity.HIGH
        proposed = (default if status == Status.ESCALATED else Severity.LOW).value
    i = LEVELS.index(proposed)
    if proposed == Severity.CRITICAL and not critical_ok:
        i = 2
    if status == Status.RESOLVED:
        return LEVELS[min(i, 1)]
    return LEVELS[max(i, 2)]
