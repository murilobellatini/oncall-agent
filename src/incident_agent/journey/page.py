"""The report page, rendered from report fields with the markup and styles of the approved mock."""

from __future__ import annotations

import json
from typing import Any

from incident_agent.journey import evaluation_tab, facts
from incident_agent.journey.fields import all_fields
from incident_agent.journey.shared import asset, document, esc, foot, ic, sev_class, stepper
from incident_agent.report.schema import STEP_CATEGORIES, IncidentReport, step_meaning

KIND_ICON = {"read": "eye", "guarded_action": "shield", "failsafe": "shield"}
CAT_CLASS = {"read": "k-read", "guarded_action": "k-guarded", "failsafe": "k-failsafe"}
LEGEND = (
    '<div class="lg" role="group" aria-label="Legend">'
    '<div class="lgc"><b>Part</b><span><i class="d dr"></i>reasoning</span><span><i class="d da"></i>action</span>'
    '<span><i class="d do"></i>observation</span><span><i class="d dg"></i>guard decision</span></div>'
    '<div class="lgc"><b>Outcome</b><span><i class="d dk"></i>ok</span><span><i class="d db"></i>blocked</span>'
    '<span><i class="d dg"></i>guard</span><span><i class="d du"></i>unverified</span></div>'
    '<div class="lgc"><b>Context</b><span><i class="d dc"></i>trigger</span><span><i class="d dc"></i>instruction</span></div>'
    '<div class="lgc"><b>Risk</b><span><i class="k k-read"></i>read</span><span><i class="k k-guarded"></i>guarded action</span>'
    '<span><i class="k k-failsafe"></i>failsafe</span></div></div>'
)


def _btn(key: str, label: str, cls: str = "lnk") -> str:
    """A button that opens a panel."""
    return f'<button class="{cls}" data-open="{key}">{ic("ext")}{esc(label)}</button>'


def top_card(r: IncidentReport, have: dict[str, Any], issue_no: int | None) -> str:
    """The first block: status, severity, root cause, who is paged, do this now, quick links, next update."""
    ok = not facts.paged(r) and r.status == "RESOLVED"
    sev = f'<span class="sevb {sev_class(r.severity)}">{esc(r.severity)}</span>' if r.severity else ""
    icon = ic("check" if ok else "alert")
    rows = f"<dt>Root cause</dt><dd>{esc(facts.root_line(r))}</dd>"
    if facts.paged(r):
        pd = (
            f'<button class="inl" data-open="pd">{esc(facts.pager(r))}</button>'
            if "pd" in have
            else esc(facts.pager(r))
        )
        rows += f"<dt>Paged</dt><dd>{pd}</dd>"
    else:
        rows += "<dt>Paged</dt><dd>Nobody, no human needed</dd>"
    if facts.do_now(r):
        rows += f"<dt>Do this now</dt><dd>{esc(facts.do_now(r))}</dd>"
    acts = "".join(_btn(k, label) for k, label in quick_links(r, have))
    if issue_no:
        acts += f'<a class="lnk fu" href="issue.html">{ic("ext")}Issue #{issue_no}</a>'
    note = "A human is paged." if facts.paged(r) else "The alerts are back within limits."
    if r.next_update:
        note += f" Next update {esc(r.next_update)}."
    return (
        f'<div class="tk2{" ok" if ok else ""}"><div class="top"><span class="big2">{icon}{facts.status_word(r)}</span>{sev}</div>'
        f'<dl class="rows">{rows}</dl><div class="acts">{acts}</div><p class="sm2">{note}</p></div>'
    )


def _section(icon: str, title: str, inner: str) -> str:
    """A titled section of the mock."""
    return f'<section class="sec2"><h2 class="s2">{ic(icon)}{title}</h2>{inner}</section>'


def happened(r: IncidentReport) -> str:
    """What happened: the model's summary, then the deploy and alert times the harness knows."""
    rc = r.root_cause
    when = ""
    if rc.get("version") and rc.get("deployed_at"):
        when = f"{esc(rc['version'])} deployed {esc(rc['deployed_at'])} UTC"
    if r.meta.get("detected_at"):
        when += f"{', ' if when else ''}alerts fired {esc(str(r.meta['detected_at'])[:5])} UTC"
    extra = f'<p class="sm2">{when}.</p>' if when else ""
    return _section("cal", "What happened", f'<div class="card2 txt"><p>{esc(r.summary)}</p>{extra}</div>')


def did(r: IncidentReport, have: dict[str, Any]) -> str:
    """What the agent did: one dot per action with its outcome."""
    items = facts.what_agent_did(r)
    if not items:
        return _section("wrench", "What the agent did", '<div class="card2 txt"><p>No action taken.</p></div>')
    lis = ""
    for i in items:
        more = (
            ' <button class="inl" data-open="lock">Blocker</button>' if i["kind"] == "fail" and "lock" in have else ""
        )
        lis += (
            f'<li class="{i["kind"]}"><span class="dot">{ic(i["icon"])}</span>'
            f'<div>{esc(i["text"])}{more} <span class="chip2 {i["chipcls"]}">{i["chip"]}</span></div></li>'
        )
    return _section("wrench", "What the agent did", f'<ol class="tline">{lis}</ol>')


def why(r: IncidentReport) -> str:
    """Why a human is needed: only when paged and the field has text."""
    if not (facts.paged(r) and r.why_human):
        return ""
    return _section("shield", "Why a human is needed", f'<div class="card2 why2"><p>{esc(r.why_human)}</p></div>')


def nexts(r: IncidentReport, have: dict[str, Any], issue_no: int | None) -> str:
    """Next steps: priority, owner and a link to the panel that explains each."""
    lis = ""
    for i, s in enumerate(facts.next_steps(r), 1):
        link = (
            f' (<button class="inl" data-open="{s["link"]}">{esc(facts.link_label(r, s["link"]))}</button>)'
            if s["link"] in have
            else ""
        )
        p = "p1" if s["prio"] == "P1" else "p2"
        lis += (
            f'<li><span class="no">{i}</span><div class="tx">{esc(s["text"])}{link}</div>'
            f'<span class="team">{esc(s["owner"])}</span><span class="chip2 {p}">{esc(s["prio"])}</span></li>'
        )
    tail = f'<p class="sm2">Follow-up issue: <a class="inl" href="issue.html">#{issue_no}</a>.</p>' if issue_no else ""
    return _section("listc", "Next steps", f'<ol class="nx">{lis}</ol>{tail}')


def _event(e: dict[str, Any]) -> str:
    """One reasoning, guard, action or observation line with its offset."""
    kind = {
        "reasoning": ("ev-r", "dr"),
        "guard_decision": ("ev-g", "dg"),
        "action": ("ev-a", "da"),
        "observation": ("ev-o", "do"),
    }
    cls, dot = kind[e["type"]]
    ts = f'<span class="ts" title="{esc(e.get("at", ""))} UTC">{e["off"]}</span>' if e["off"] else ""
    text = e["text"]
    if e["type"] == "action" and e["tool"]:
        args = text[len(e["tool"]) + 1 : -1] if text.startswith(e["tool"] + "(") else ""
        body = f'<code class="tool">{esc(e["tool"])}</code><span class="cat {CAT_CLASS[e["category"]]}">{STEP_CATEGORIES[e["category"]]}</span>'
        body += f'<span class="ar2">{esc(args)}</span>' if args else ""
    elif e["type"] == "observation" and len(text) > 100:
        body = f'<details class="ob"><summary>{esc(text[:100])}...</summary>{esc(text)}</details>'
    else:
        body = esc(text)
    return f'<div class="ev {cls}">{ts}<i class="d {dot}"></i><div class="evt">{body}</div></div>'


def _row(row: dict[str, Any]) -> str:
    """One step: its icon, its events in order and its outcome chip."""
    evs = row["events"]
    cat = evs[0]["category"]
    bad = any(step_meaning(e) == "failure" for e in evs)
    grd = any(e["category"] == "failsafe" for e in evs)
    outcome, chip = (
        ("o-bad", ("blocked", "c-f")) if bad else ("o-grd", ("guard", "c-g")) if grd else ("o-ok", ("ok", "c-o"))
    )
    kind = "guard" if cat != "read" else "obs"
    body = "".join(_event(e) for e in evs)
    return (
        f'<li class="{kind} {outcome}"><span class="no">{row["n"]}</span><span class="ty">{ic(KIND_ICON[cat])}</span>'
        f'<div class="st2">{body}</div><span class="chip2 {chip[1]}">{chip[0]}</span></li>'
    )


def _context(r: IncidentReport) -> str:
    """The two context rows before step 1: the trigger (alerts and deploy) and the standing instruction."""
    lines = [e["event"] for e in r.timeline[:2]]
    alerts = [x.strip() for x in lines[1].removeprefix("alerts:").split(";")] if len(lines) > 1 else []
    when = f"Alerts received at {esc(str(r.meta.get('detected_at') or facts.DETECTED)[:5])} UTC."
    tg = "".join(f"<div>{esc(x)}</div>" for x in [*alerts, *lines[:1]])
    return (
        f'<li class="ctx"><span class="no">0</span><span class="ty">{ic("alert")}</span><div class="st2"><div class="lb">Trigger</div>'
        f'<div class="rs">{when}</div><div class="tg">{tg}</div></div></li>'
        f'<li class="ctx"><span class="no">0</span><span class="ty">{ic("book")}</span><div class="st2"><div class="lb">Instruction</div>'
        f'<div class="rs">{esc(facts.INSTRUCTION)}</div></div></li>'
    )


def all_steps(r: IncidentReport) -> str:
    """The folded block with the sticky legend and every step in order."""
    rows = facts.event_rows(r)
    if not rows:
        return ""
    ctx = _context(r) if r.timeline else ""
    return (
        f'<details class="all"><summary>{ic("list")}Trigger and {len(rows)} steps{ic("chev").replace('class="i"', 'class="i chev" style="margin-left:auto"')}'
        f'</summary>{LEGEND}<ol class="rl">{ctx}{"".join(_row(x) for x in rows)}</ol></details>'
    )


def script(have: dict[str, Any]) -> str:
    """The sticky legend, the panel data and the panel code of the mock."""
    data = json.dumps(have).replace("</", "<\\/")
    return f"<script>{asset('report_sticky.js')}\nconst P={data};\n{asset('report_panel.js')}</script>"


PANEL_BOX = (
    '<div class="scrim" id="scrim"></div><aside id="panel" role="dialog" aria-modal="true" aria-labelledby="pt">'
    f'<div class="ph"><span class="url" id="purl"></span><button class="x" id="close">{ic("x")}Close '
    '<small style="color:var(--mute);font-weight:500">Esc</small></button></div><div class="pb" id="pbody"></div></aside>'
)


def model_chip(r: IncidentReport) -> str:
    """A small chip at the top with the model that ran it (AC-DV8.6)."""
    model = r.meta.get("model")
    style = (
        "display:inline-block;border:1px solid var(--acc,#5ab0ff);border-radius:99px;padding:2px 10px;font-size:12px"
    )
    return (
        f'<p class="sm2"><span class="model-chip" style="{style}">model {esc(str(model))}</span></p>' if model else ""
    )


# Panel functions (from panels.py)
def _kv(rows: list[tuple[str, str]]) -> str:
    """A definition list of label and value."""
    return '<dl class="kv">' + "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"


def _dash(r: IncidentReport) -> dict[str, str]:
    """Alert metrics now versus their limit."""
    rows = []
    for m in r.metrics:
        scale = max(m["peak"], m["slo"], m["after"]) or 1
        bad = ' class="bad"' if m["after"] > m["slo"] else ""
        rows.append(
            f"<div><small>{esc(facts.metric_label(m))}</small><b{bad}>{m['after']}{esc(facts.unit(m['metric']))}</b> "
            f"<em>limit {m['slo']} · peak {m['peak']}</em>"
            f'<div class="bar"><i style="width:{round(100 * m["after"] / scale, 1)}%"></i>'
            f'<u style="left:{round(100 * m["slo"] / scale, 1)}%"></u></div></div>'
        )
    html = f'<h4 id="pt">Dashboard summary</h4><div class="sub">Alert metrics, now vs limit</div><div class="m">{"".join(rows)}</div>'
    return {"url": f"sim://dashboard/{r.root_cause.get('culprit_service')}", "html": html}


def _deploy(r: IncidentReport) -> dict[str, str]:
    """The release of the culprit and the evidence the agent found."""
    rc = r.root_cause
    rows = [("Service", esc(rc.get("culprit_service"))), ("Version", esc(rc.get("version")))]
    if rc.get("deployed_at"):
        rows.insert(1, ("Deployed", esc(rc["deployed_at"]) + " UTC"))
    ev = "\n".join(f"{e.get('source')}: {e.get('finding')}" for e in r.evidence)
    html = f'<h4 id="pt">Release {esc(rc.get("version"))}</h4><div class="sub">Facts and evidence</div>{_kv(rows)}<pre>{esc(ev)}</pre>'
    return {"url": f"sim://deployments/{rc.get('culprit_service')}/{rc.get('version')}", "html": html}


def _lock(r: IncidentReport) -> dict[str, str]:
    """What blocked the last failed action."""
    tool = r.blocker.split(":", 1)[0]
    failed = [a for a in r.actions if a["outcome"].startswith("failed")]
    rows = [("Blocked action", esc(tool)), ("Tries", str(len(failed)))]
    html = f'<h4 id="pt">Blocker</h4><div class="sub">Last failed action</div>{_kv(rows)}<pre>{esc(r.blocker)}</pre>'
    return {"url": f"sim://blockers/{tool}", "html": html}


def _pager(r: IncidentReport) -> dict[str, str]:
    """The page sent to the team."""
    e = r.escalation
    rows = [("Team", esc(e.get("team"))), ("Reason", esc(e.get("reason"))), ("Severity", esc(r.severity))]
    if r.next_update:
        rows.append(("Next update", esc(r.next_update) + " UTC"))
    html = f'<h4 id="pt">Page {esc(e.get("page_id"))}</h4><div class="sub">{esc(e.get("team"))}</div>{_kv(rows)}'
    html += '<div class="cta"><a class="btn sm alt" href="notify.html" style="text-decoration:none">See the page and email</a></div>'
    return {"url": f"sim://pager/{e.get('page_id')}", "html": html}


def panels(r: IncidentReport) -> dict[str, dict[str, str]]:
    """Every panel the data supports: dashboard (metrics), release (version), blocker (a failed action), page."""
    out: dict[str, dict[str, str]] = {}
    if r.metrics:
        out["dash"] = _dash(r)
    if r.root_cause.get("version"):
        out["deploy"] = _deploy(r)
    if r.blocker:
        out["lock"] = _lock(r)
    if facts.paged(r):
        out["pd"] = _pager(r)
    return out


def quick_links(r: IncidentReport, have: dict[str, Any]) -> list[tuple[str, str]]:
    """(panel key, label) of the buttons under the top card, only for panels that exist."""
    return [(k, facts.link_label(r, k)) for k in ("dash", "lock", "deploy") if k in have]


def render_page(
    r: IncidentReport, issue_no: int | None = None, case: str | None = None, raw_files: list[str] | None = None
) -> str:
    """The report as one standalone HTML file (step 2 of the journey); `raw_files` adds every field, collapsed."""
    have = panels(r)
    fields = all_fields(r, raw_files) if raw_files else ""
    body = (
        f'<div class="wrap">{stepper("report")}{model_chip(r)}{evaluation_tab.nav()}<div id="tab-report">{top_card(r, have, issue_no)}'
        f"{happened(r)}{did(r, have)}{why(r)}{nexts(r, have, issue_no)}{all_steps(r)}{fields}</div>"
        f"{evaluation_tab.panel(r, case)}{foot(r.meta)}</div>{PANEL_BOX}"
    )
    css = asset("report.css") + evaluation_tab.CSS
    return document(f"Incident report {r.incident_id}", css, body, script(have) + evaluation_tab.JS)
