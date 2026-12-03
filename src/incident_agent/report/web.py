"""The standalone HTML report, built by the harness from the finished report. The model writes no HTML."""

from __future__ import annotations

from html import escape
from typing import Any

from incident_agent.report import palette
from incident_agent.report.css import CSS
from incident_agent.report.glance import bars, ctas, next_steps, sentence, tiles
from incident_agent.report.icons import icon, sprite
from incident_agent.report.schema import IncidentReport
from incident_agent.report.view import briefing, bullets, step_rows


def _btn(label: str, href: str, primary: bool = False) -> str:
    """A link button that points at a simulated endpoint or a sibling file."""
    cls = "btn pri" if primary else "btn"
    return f'<a class="{cls}" href="{escape(href)}">{escape(label)}{icon("ext")}</a>'


def hero_html(r: IncidentReport) -> str:
    """The hero: status badge, incident id, headline, one line and the buttons."""
    b = briefing(r)
    mark = icon("alert") if b["meaning"] == "failure" else icon("check")
    links = ctas()
    buttons = "".join(_btn(c["label"], c["href"], i == 0) for i, c in enumerate(links))
    buttons += _btn("Markdown", f"{r.incident_id}.md")
    return (
        f'<div class="hero m-{b["meaning"]}"><div class="top"><span class="badge">{mark}{escape(b["status"])}</span>'
        f"<span>{escape(b['incident_id'])}</span>"
        f"<span>{escape(b['category'].replace('_', ' '))}, confidence {b['confidence']}</span></div>"
        f'<h1>{escape(b["headline"])}</h1><p class="sub">{escape(sentence(r))}</p>'
        f'<div class="cta">{buttons}</div></div>'
    )


def _tile(t: dict[str, Any]) -> str:
    """One tile: icon, label and a big value or action chips."""
    if "chips" in t:
        chips = "".join(
            f'<span class="chip m-{c["meaning"]}">{icon("x" if c["meaning"] == "failure" else "check")}'
            f"{escape(c['text'])}</span>"
            for c in t["chips"]
        )
        body = f'<div class="chips">{chips}</div>'
    else:
        small = f'<div class="s">{escape(t["small"])}</div>' if t["small"] else ""
        body = f'<div class="big">{escape(t["big"])}</div>{small}'
    head = f'<div class="ico">{icon(t["icon"])}</div><div class="n">{t["label"]}</div>'
    return f'<div class="t m-{t["meaning"]}">{head}{body}</div>'


def briefing_html(r: IncidentReport) -> str:
    """The first screen: hero and the four tiles (also the preview on the page card)."""
    return hero_html(r) + '<div class="flow">' + "".join(_tile(t) for t in tiles(r)) + "</div>"


def _prio(priority: str) -> str:
    """P1 is a failure colour, any other priority a guard colour."""
    return "failure" if priority == "P1" else "guard"


def steps_box(r: IncidentReport) -> str:
    """Your next steps: priority, item, owner and a link button each."""
    items = next_steps(r)
    rows = (
        "".join(
            f'<div class="todo"><span class="p m-{_prio(s["priority"])}">{escape(s["priority"])}</span>'
            f"<div><b>{escape(s['item'])}</b><small>{escape(s['owner'])}</small></div>"
            f"{_btn(s['label'], s['href'])}</div>"
            for s in items
        )
        or '<div class="s">none</div>'
    )
    return f'<div class="box"><h2>YOUR NEXT STEPS</h2>{rows}</div>'


def bars_box(r: IncidentReport) -> str:
    """Peak versus limit: one bar per alert metric, empty for an old report without metrics."""
    rows = bars(r)
    if not rows:
        return ""
    body = "".join(
        f'<div class="bar"><span class="l">{escape(b["label"])}</span>'
        f'<span class="cap">peak {escape(b["peak"])} &middot; now {escape(b["now"])}'
        f" &middot; limit {escape(b['limit'])}</span>"
        f'<div class="trk"><div class="fill m-{b["peak_meaning"]}" style="width:{b["fill"]}%"></div>'
        f'<div class="lim" style="left:{b["lim"]}%"></div>'
        f'<div class="now m-{b["now_meaning"]}" style="left:{b["at"]}%"></div></div></div>'
        for b in rows
    )
    return (
        f'<div class="box"><h2>PEAK VS LIMIT</h2><div class="bars">{body}</div>'
        '<div class="cap" style="margin-top:8px">Black line = limit. Dot = now.</div></div>'
    )


def _fold(title: str, inner: str) -> str:
    """A closed expandable section."""
    return f"<details><summary>{icon('chev')}{escape(title)}</summary>{inner}</details>"


def _ul(items: list[str]) -> str:
    """A bullet list."""
    return "<ul>" + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>"


def folds_html(r: IncidentReport) -> str:
    """The closed sections: summary, evidence, ruled out, actions and risk, and the step audit."""
    evidence = [f"[{e.get('source')}] {e.get('finding')}" for e in r.evidence]
    ruled = [f"{x.get('hypothesis')}: {x.get('why')}" for x in r.ruled_out]
    more = "".join(
        f"<h3>{t}</h3>{_ul(i)}" for t, i in bullets(r) if t in ("Action taken", "Verification", "Residual risk")
    )
    out = [
        _fold("Summary", f"<p>{escape(r.summary)}</p>"),
        _fold("Evidence", _ul(evidence or ["none"])),
        _fold("Ruled out", _ul(ruled or ["none"])),
        _fold("Actions and risk", more),
    ]
    rows = step_rows(r)
    if rows:
        steps = "".join(
            f'<div class="step m-{s["meaning"]}"><b>{s["n"]} {s["type"]}, {s["category"]}</b> {escape(s["text"])}</div>'
            for s in rows
        )
        out.append(_fold(f"All steps ({len(rows)})", steps))
    return "".join(out)


def render_html(r: IncidentReport) -> str:
    """The whole page: one file, no script, no external link, colours from the palette."""
    boxes = steps_box(r) + bars_box(r)
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>Incident report {escape(r.incident_id)}</title>"
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<style>{palette.css_vars()}{CSS}</style></head><body>{sprite()}<div class="w">'
        '<div class="brand"><b>OnCall Agent</b><span>Incident report</span></div>'
        f'{briefing_html(r)}<div class="row{"" if r.metrics else " one"}">{boxes}</div>{folds_html(r)}'
        "</div></body></html>\n"
    )
