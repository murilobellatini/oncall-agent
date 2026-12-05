"""The chat message of the journey (step 1): one alert post, one agent post edited per step, then the outcome card."""

from __future__ import annotations

import json
from typing import Any

from incident_agent.journey import facts
from incident_agent.journey.facts import metric_label, unit, words
from incident_agent.journey.fakes import CHANNEL, WORKSPACE
from incident_agent.journey.shared import asset, document, esc, foot, ic, sev_class, stepper
from incident_agent.report.schema import IncidentReport


def _args(e: dict[str, Any]) -> dict[str, Any]:
    """The arguments inside an action text `tool({...})`; empty when they do not parse."""
    t = e["text"]
    try:
        return dict(json.loads(t[len(e["tool"]) + 1 : -1]))
    except (ValueError, TypeError):
        return {}


def _duration(r: IncidentReport, rows: list[dict[str, Any]], i: int) -> str:
    """How long a step took: from its first event to the first of the next step."""
    if i + 1 >= len(rows) or not rows[i]["events"][0].get("at"):
        return ""
    d = facts.seconds(rows[i + 1]["events"][0]["at"]) - facts.seconds(rows[i]["events"][0]["at"])
    return f"{d}s" if d < 60 else f"{d // 60}m"


def items(r: IncidentReport) -> list[dict[str, str]]:
    """One checklist line per step that did something: text, kind (ok, no, wr), icon and time."""
    rows, out = facts.event_rows(r), []
    for i, row in enumerate(rows):
        act = next(
            (e for e in row["events"] if e["type"] == "action" and e["tool"] not in (None, "submit_report")), None
        )
        if not act:
            continue
        failed = any(e["type"] == "observation" and e["text"].startswith(("ERROR", "BAD")) for e in row["events"])
        unhealthy = any("healthy=False" in e["text"] for e in row["events"])
        guarded = act["category"] != "read"
        text = facts.phrase(act["tool"], _args(act), failed) if guarded else f"Checked {words(act['tool'])}"
        kind, icon = (
            ("no", "x")
            if failed
            else ("wr", "restart")
            if unhealthy
            else ("ok", "page" if act["tool"] == "page_oncall" else "check")
        )
        at = act.get("at", "")[:5]
        tm = " · ".join(x for x in (at, _duration(r, rows, i)) if x)
        out.append({"text": text + ("." if guarded else ""), "kind": kind, "icon": icon, "tm": tm})
    return out


def _alert(r: IncidentReport) -> str:
    """The alert post: the alerts that fired and where each metric stood."""
    events = [e["event"] for e in r.timeline if e["event"].startswith("alerts:")]
    alerts = [x.strip() for x in events[0].removeprefix("alerts:").split(";")] if events else []
    at = esc(str(r.meta.get("detected_at") or facts.DETECTED)[:5])
    peaks = " · ".join(
        f"{esc(metric_label(m))} <b>{m['peak']}{esc(unit(m['metric']))}</b> (limit {m['slo']})" for m in r.metrics
    )
    rc = r.root_cause
    dep = (
        f"Deploy {esc(rc.get('culprit_service'))} {esc(rc.get('version'))} at {esc(rc.get('deployed_at'))}"
        if rc.get("version")
        else ""
    )
    head = f"FIRING ({len(alerts)}) " + ", ".join(alerts)
    return (
        f'<div class="msg" id="m1"><div class="av al">{ic("alert")}</div><div><div class="who2">Alertmanager<span class="app-tag">APP</span>'
        f'<small>{at}</small></div><div class="att"><h4>{esc(head)}</h4>{peaks}<br>'
        f'<span style="color:var(--mute)">{dep}</span></div></div></div>'
    )


def _agent(r: IncidentReport) -> str:
    """The agent post that is edited as each step finishes: one line per step."""
    lis = "".join(
        f'<li class="{i["kind"]}">{ic(i["icon"])}<span class="tx">{esc(i["text"])}</span><span class="tm">{esc(i["tm"])}</span></li>'
        for i in items(r)
    )
    first = r.steps[0].get("at", "")[:5] if r.steps else ""
    last = r.steps[-1].get("at", "")[:5] if r.steps else ""
    return (
        f'<div class="msg" id="m2"><div class="av ag">{ic("search")}</div><div><div class="who2">Incident Agent<span class="app-tag">APP</span>'
        f'<small>{first}</small><small class="ed" id="ed" hidden>(edited {last})</small></div>'
        f'<div style="margin-top:2px"><b>Investigating {esc(r.incident_id)}</b></div><ul class="chk">{lis}</ul>'
        f'<div class="thread">{len(facts.event_rows(r))} steps in thread</div></div></div>'
    )


def final_card(r: IncidentReport, issue_no: int | None) -> str:
    """The outcome message: fixed or not, root cause, who is paged, do this now and the buttons."""
    ok = not facts.paged(r) and r.status == "RESOLVED"
    sev = f'<span class="sev {sev_class(r.severity)}">{esc(r.severity)}</span>' if r.severity else ""
    rows = f"<dt>Root cause</dt><dd>{esc(facts.root_line(r))}</dd>"
    rows += (
        f'<dt>Paged</dt><dd><a href="notify.html">{esc(facts.pager(r))}</a></dd>'
        if facts.paged(r)
        else "<dt>Paged</dt><dd>Nobody, no human needed</dd>"
    )
    if facts.do_now(r):
        rows += f"<dt>Do this now</dt><dd><b>{esc(facts.do_now(r))}</b></dd>"
    btns = f'<a class="btn" href="report.html">{ic("ext")}Open report</a>'
    if issue_no:
        btns += f'<a class="btn ghost" href="issue.html">{ic("gh")}View issue</a>'
    if facts.paged(r):
        btns += f'<a class="btn ghost" href="notify.html">{ic("page")}Page details</a>'
    note = esc(r.why_human) if facts.paged(r) and r.why_human else "The alerts are back within limits."
    note += f" Next update {esc(r.next_update)}." if r.next_update else ""
    last = r.steps[-1].get("at", "")[:5] if r.steps else ""
    return (
        f'<div class="msg" id="m3"><div class="av ag">{ic("flag")}</div><div style="min-width:0"><div class="who2">Incident Agent'
        f'<span class="app-tag">APP</span><small>{last}</small></div><div class="oc{" ok" if ok else ""}"><div class="top">'
        f'<span class="big2">{facts.status_word(r)}</span>{sev}</div><dl class="fieldrow">{rows}</dl><div class="acts">{btns}</div>'
        f'<div style="margin-top:8px"><small style="color:var(--mute)">{note}</small></div></div></div></div>'
    )


def render_chat(r: IncidentReport, issue_no: int | None = None) -> str:
    """The channel as one standalone HTML file with the replay of the mock."""
    body = (
        f'<div class="app">{stepper("chat")}<div class="bar2"><b>Where the team gets the bot message</b>'
        f'<button class="replay" id="replay" style="margin-left:auto">{ic("restart")}Replay</button></div><div class="chat" id="chat">'
        f'<div class="side"><b>{WORKSPACE}</b><div>#general</div><div class="on"># {CHANNEL}</div><div>#deploys</div></div>'
        f'<div class="ch"><div class="chh"><span id="chname"># {CHANNEL}</span></div><div class="msgs">'
        f"{_alert(r)}{_agent(r)}{final_card(r, issue_no)}</div></div></div>{foot(r.meta)}</div>"
    )
    return document(f"Alert channel {r.incident_id}", asset("index.css"), body, f"<script>{asset('chat.js')}</script>")
