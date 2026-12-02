"""Human-readable terminal rendering of an IncidentReport."""

from __future__ import annotations

from incident_agent.report.schema import IncidentReport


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
