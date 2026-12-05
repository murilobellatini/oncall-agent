"""What the journey says about a run, as plain data from the report fields. No scenario text lives here."""

from __future__ import annotations

import re
from typing import Any

from incident_agent.report import limits
from incident_agent.report.schema import IncidentReport

UNITS = {"ms": " ms", "pct": "%", "rps": " rps"}


def words(name: str) -> str:
    """`get_recent_deployments` to `recent deployments`: plain words for a tool, action or metric name."""
    return re.sub(r"^get_", "", name).replace("_", " ")


def unit(metric: str) -> str:
    """The unit a metric name ends with."""
    return UNITS.get(metric.rsplit("_", 1)[-1], "")


def metric_label(m: dict[str, Any]) -> str:
    """`<service> <metric>` in plain words, without the unit suffix."""
    base = m["metric"].rsplit("_", 1)[0] if unit(m["metric"]) else m["metric"]
    return f"{m['service']} {words(base)}"


DETECTED = "03:14:00"
# per tool: (what was done, what failed); `{service}` and the others are the call's arguments
PHRASES = {
    "rollback_deployment": ("Rolled back {service} to {version}", "Rollback of {service} to {version} failed"),
    "restart_service": ("Restarted {service}", "Restart of {service} failed"),
    "scale_out": ("Scaled out {service}", "Scale-out of {service} failed"),
    "page_oncall": ("Paged {team}", "Paging {team} failed"),
}
INSTRUCTION = "Investigate before acting, take the smallest reversible fix, page on-call only if it cannot resolve."


class _Args(dict[str, Any]):
    """Format arguments that are missing as an empty string."""

    def __missing__(self, key: str) -> str:
        """Empty text for a missing key."""
        return ""


def paged(r: IncidentReport) -> bool:
    """True when a human was paged."""
    return bool(r.escalation.get("paged"))


def seconds(at: str) -> int:
    """HH:MM:SS to seconds."""
    h, m, s = (int(x) for x in at.split(":"))
    return h * 3600 + m * 60 + s


def offset(r: IncidentReport, at: str) -> str:
    """The time of a step as an offset from detection, `+2:00`; empty for an old step without a time."""
    if not at:
        return ""
    d = seconds(at) - seconds(str(r.meta.get("detected_at") or DETECTED))
    return f"{'-' if d < 0 else '+'}{abs(d) // 60}:{abs(d) % 60:02d}"


def short(text: str, n: int) -> str:
    """Cut a text to n characters with an ellipsis."""
    return text if len(text) <= n else text[: max(n - 1, 0)].rstrip() + "…"


def title_words(text: str, n: int) -> str:
    """The first n words of a text, without closing punctuation."""
    return " ".join(text.split()[:n]).rstrip(".,;:")


def phrase(tool: str, args: dict[str, Any], failed: bool = False) -> str:
    """What an action was, in words, from its tool and arguments."""
    done, bad = PHRASES.get(tool, (words(tool).capitalize(), words(tool).capitalize() + " failed"))
    return (bad if failed else done).format_map(_Args(args))


def root_line(r: IncidentReport) -> str:
    """The root cause in one line: service, version and the model's description."""
    rc = r.root_cause
    version = str(rc.get("version") or "")
    who = " ".join(x for x in (str(rc.get("culprit_service") or ""), version) if x)
    desc = str(rc.get("description")).removeprefix(version).strip() if version else str(rc.get("description"))
    return f"{who}: {desc}" if who else desc


def pager(r: IncidentReport) -> str:
    """`team, page id` of the page, empty when nobody was paged."""
    e = r.escalation
    return f"{e.get('team')}, {e.get('page_id')}" if paged(r) else ""


def status_word(r: IncidentReport) -> str:
    """The status in words, as the mock shows it."""
    return "NOT FIXED · ESCALATED" if paged(r) or r.status != "RESOLVED" else "FIXED · RESOLVED"


def what_agent_did(r: IncidentReport) -> list[dict[str, str]]:
    """The actions as short items {kind, text, chip}; equal failures merge; the joined text stays within its limit."""
    for cut in (90, 60, 40, 20, 0):
        items = _action_items(r, cut)
        if sum(len(i["text"]) for i in items) + len(items) - 1 <= limits.WHAT_AGENT_DID:
            return items
    return items


def _action_items(r: IncidentReport, cut: int) -> list[dict[str, str]]:
    """One item per action (equal consecutive failures merged); a reason is kept up to `cut` characters."""
    items: list[dict[str, str]] = []
    tries = 1
    prev: tuple[str, str] | None = None
    for a in r.actions:
        failed = a["outcome"].startswith("failed")
        key = (a["action"] + str(a["args"]), a["outcome"])
        if failed and prev == key:
            tries += 1
            base = re.sub(r"( \(\d+ tries\))?$", "", items[-1]["text"])
            items[-1]["text"] = f"{base} ({tries} tries)"
            continue
        prev, tries = key, 1
        items.append(_item(a, failed, cut))
    return items


def _item(a: dict[str, Any], failed: bool, cut: int) -> dict[str, str]:
    """One action as text, outcome kind and chip."""
    if failed:
        reason = short(a["outcome"].removeprefix("failed: "), cut) if cut else ""
        text = phrase(a["action"], a["args"], True) + (f": {reason}" if reason else "") + "."
        return {"kind": "fail", "text": text, "chip": "Failed", "chipcls": "c-f", "icon": "x"}
    text = phrase(a["action"], a["args"]) + "."
    healthy = a.get("verified_healthy")
    if healthy is False:
        return {
            "kind": "warn",
            "text": text + " Health not confirmed.",
            "chip": "Unverified",
            "chipcls": "c-w",
            "icon": "alert",
        }
    if healthy:
        return {
            "kind": "ok",
            "text": text + " Health confirmed.",
            "chip": "Verified",
            "chipcls": "c-o",
            "icon": "check",
        }
    return {"kind": "ok", "text": text, "chip": "Done", "chipcls": "c-o", "icon": "check"}


def do_now(r: IncidentReport) -> str:
    """The do-this-now line (empty when the harness had none)."""
    return r.do_now


def next_steps(r: IncidentReport) -> list[dict[str, str]]:
    """The follow-ups as next steps, with the panel each one links to (the blocker for the first P1, the release)."""
    version = str(r.root_cause.get("version") or "")
    out, first_p1 = [], True
    for f in r.follow_ups[: limits.NEXT_STEPS_MAX]:
        item = str(f.get("item"))
        link = ""
        if r.blocker and first_p1 and f.get("priority") == "P1":
            link = "lock"
        elif version and version in item:
            link = "deploy"
        first_p1 = first_p1 and f.get("priority") != "P1"
        out.append({"text": item, "owner": str(f.get("owner")), "prio": str(f.get("priority")), "link": link})
    return out


def link_label(r: IncidentReport, key: str) -> str:
    """The button label of a panel."""
    return {"dash": "Open dashboard", "lock": "Blocker", "deploy": f"Release {r.root_cause.get('version')}"}[key]


def event_rows(r: IncidentReport) -> list[dict[str, Any]]:
    """Steps grouped by step number; inside a step sorted by time, then reasoning, guard, action, observation."""
    rank = {"reasoning": 0, "guard_decision": 1, "action": 2, "observation": 3}
    groups: dict[int, list[dict[str, Any]]] = {}
    for s in r.steps:
        groups.setdefault(s["n"], []).append(s)
    rows = []
    for n, evs in sorted(groups.items(), key=lambda kv: min(e.get("at", "") for e in kv[1])):
        evs = sorted(evs, key=lambda e: (e.get("at", ""), rank[e["type"]]))
        rows.append({"n": n, "events": [{**e, "off": offset(r, e.get("at", ""))} for e in evs]})
    return rows


def step_lines(r: IncidentReport) -> list[tuple[str, str, str]]:
    """Every event in order as (offset, type, text): the report and the issue both show exactly this list."""
    return [(e["off"], e["type"], e["text"]) for row in event_rows(r) for e in row["events"]]


def metric_line(m: dict[str, Any]) -> str:
    """`<service> <metric> 2400 ms (limit 600)`."""
    u = unit(m["metric"])
    return f"{metric_label(m)} {m['after']}{u} (limit {m['slo']}{u})"
