#!/usr/bin/env python3
"""Generate the SVG diagrams (docs/assets/diagrams/) and, with --banners, the section banners (docs/assets/banners/).

Usage: python scripts/generators/make_diagrams.py [--banners]
Banners come from banners.json beside this file (re-run after editing it or VERSION); no dependencies.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "board"))
from sync_board import (  # noqa: E402
    ACCEPTANCE,
    AGENT_TURN,
    BACKLOG,
    COLUMN_STYLE,
    COLUMNS,
    DONE,
    IN_DEVELOPMENT,
    OWNER_TURN,
    SPEC_REVIEW,
    SPECIFICATION,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "diagrams"
BANNER_OUT = ROOT / "docs" / "assets" / "banners"
W = 1280
ACC, OK, BAD, WARN, MUTE = "#5ab0ff", "#4cd08a", "#ff7b72", "#e3b341", "#7f9bbf"
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"


DARK = False  # True writes the always-dark variant used on the dark slides


def svg(h: int, body: str, label: str) -> str:
    """Transparent, animated SVG. Light and dark GitHub themes are handled by a media query."""
    dark = "--t:#f2f6fc;--m:#9db5d4;--f:#ffffff14"
    light = "--t:#0b1f3a;--m:#4a6585;--f:#0b1f3a10"
    theme = f":root{{{dark}}}" if DARK else f":root{{{light}}}@media (prefers-color-scheme:dark){{:root{{{dark}}}}}"
    style = (
        f"{theme}.t{{fill:var(--t)}}.m{{fill:var(--m)}}.bx{{fill:var(--f)}}"
        ".flow{stroke-dasharray:7 6;animation:dash 1.1s linear infinite}@keyframes dash{to{stroke-dashoffset:-26}}"
        ".pulse{animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{opacity:.5}}"
        "@media (prefers-reduced-motion:reduce){.flow,.pulse{animation:none}}"
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(label)}">
<style>{style}</style>
<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10z" fill="{MUTE}"/></marker></defs>
<g font-family="{FONT}">{body}</g>
</svg>
'''


def txt(
    x: float, y: float, s: str, size: int = 16, fill: str = "#a9c1e0", weight: int = 400, anchor: str = "middle"
) -> str:
    """Txt."""
    look = 'class="t"' if fill == "#ffffff" else 'class="m"' if fill in ("#a9c1e0", MUTE) else f'fill="{fill}"'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" {look} text-anchor="{anchor}">{escape(s)}</text>'


def box(x: float, y: float, w: float, h: float, title: str, sub: str = "", c: str = ACC) -> str:
    """Box."""
    cx = x + w / 2
    r = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="bx" stroke="{c}" stroke-width="1.6"/>'
    if not sub:
        return r + txt(cx, y + h / 2 + 7, title, 21, "#ffffff", 700)
    return r + txt(cx, y + h / 2 - 3, title, 21, "#ffffff", 700) + txt(cx, y + h / 2 + 22, sub, 15)


def panel(x: float, y: float, w: float, h: float, title: str, lines: list[str], c: str) -> str:
    """Panel."""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" class="bx" stroke="{c}" stroke-width="1.6"/>'
    out += txt(x + 28, y + 44, title, 24, "#ffffff", 700, "start")
    for i, line in enumerate(lines):
        out += txt(x + 28, y + 86 + i * 32, "• " + line, 18, "#a9c1e0", 400, "start")
    return out


def arrow(pts: list[tuple[float, float]], c: str = MUTE, label: str = "") -> str:
    """Arrow."""
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    out = f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2" marker-end="url(#a)" class="flow"/>'
    if label:
        (x1, y1), (x2, y2) = pts[0], pts[1]
        out += txt((x1 + x2) / 2, (y1 + y2) / 2 - 8, label, 14, c)
    return out


def overview() -> str:
    """Overview."""
    b = box(40, 130, 220, 100, "4 alerts", "03:14 UTC", BAD)
    b += '<rect x="330" y="40" width="520" height="280" rx="18" fill="none" stroke="#5ab0ff" stroke-dasharray="6 6" stroke-opacity=".6"/>'
    b += txt(352, 70, "AGENT", 14, ACC, 700, "start")
    b += box(355, 95, 140, 80, "Gemini", "investigates") + box(520, 95, 140, 80, "Guard", "allow / deny", OK)
    b += box(685, 95, 140, 80, "Tools", "9 stubs") + box(685, 215, 140, 80, "Verify", "alert metrics", OK)
    b += arrow([(260, 180), (330, 180)]) + arrow([(495, 135), (520, 135)]) + arrow([(660, 135), (685, 135)])
    b += arrow([(755, 175), (755, 215)]) + arrow([(685, 255), (425, 255), (425, 175)], MUTE)
    b += box(930, 60, 310, 100, "RESOLVED", "verified healthy, no page", OK) + box(
        930, 200, 310, 100, "ESCALATED", "page on-call + full report", WARN
    )
    b += arrow([(850, 110), (930, 110)], OK) + arrow([(850, 250), (930, 250)], WARN)
    return svg(360, b, "Overview: alerts to agent to resolved or escalated")


def layers() -> str:
    """Layers."""
    b = box(
        40,
        30,
        1200,
        90,
        "core/   the agent loop",
        "model proposes · guard decides · tool runs · harness verifies · harness finalizes",
    )
    b += box(40, 170, 380, 100, "llm/", "Gemini client · scripted fake") + box(
        450, 170, 380, 100, "tools/", "read · action · registry = allowlist"
    )
    b += box(860, 170, 380, 100, "safety/", "policy · guardrails · injection", OK)
    b += box(40, 310, 580, 90, "report/", "IncidentReport schema + renderer") + box(
        660, 310, 580, 90, "sim/", "deterministic fake fintech · 4 scenarios", MUTE
    )
    b += "".join(arrow([(cx, 120), (cx, 170)]) for cx in (230, 640, 1050)) + arrow([(860, 220), (830, 220)], OK)
    b += arrow([(640, 270), (800, 310)])
    return svg(430, b, "Six layers")


def loop() -> str:
    """Loop."""
    xs = [40 + i * 252.5 for i in range(5)]
    items = [
        ("Gemini", "proposes a call", ACC),
        ("Guard", "allow or deny", OK),
        ("Tool", "runs on the world", ACC),
        ("Verify", "metrics vs SLO", OK),
        ("Report", "harness sets status", ACC),
    ]
    b = "".join(box(x, 120, 190, 100, t, s, c) for x, (t, s, c) in zip(xs, items, strict=True))
    b += "".join(arrow([(x + 190, 170), (x + 252.5, 170)]) for x in xs[:4])
    b += box(xs[1] - 15, 20, 220, 56, "Denied: told why", "", BAD) + arrow([(xs[1] + 95, 120), (xs[1] + 95, 76)], BAD)
    b += arrow([(xs[3] + 95, 220), (xs[3] + 95, 270), (xs[0] + 95, 270), (xs[0] + 95, 220)])
    b += txt(640, 262, "result, verification or denial goes back to the model", 15)
    b += txt(
        640,
        302,
        "One agent, no sub-agents: reason, call a tool, observe, repeat. Budget: 12 steps, 3 actions.",
        15,
        "#ffffff",
    )
    b += txt(640, 326, "The last 2 steps only allow submit_report or page_oncall.", 14, MUTE)
    return svg(350, b, "The agent loop")


def decision() -> str:
    """Decision."""
    b = box(40, 120, 170, 80, "Agent reports", "or steps run out") + box(
        265, 120, 190, 80, "Healthy?", "metrics vs SLO", OK
    )
    b += box(510, 120, 190, 80, "Confident?", "≥ 0.7", OK) + box(755, 120, 190, 80, "Fixed it?", "acted, no page", OK)
    b += box(1000, 120, 240, 80, "RESOLVED", "", OK) + box(1000, 250, 240, 80, "ESCALATED", "", WARN)
    b += box(380, 270, 260, 70, "Code pages on-call", "", WARN)
    for x1, x2 in ((210, 265), (455, 510), (700, 755), (945, 1000)):
        b += arrow([(x1, 160), (x2, 160)], OK, "yes" if x1 > 210 else "")
    b += arrow([(360, 200), (470, 270)], WARN, "") + arrow([(605, 200), (550, 270)], WARN)
    b += arrow([(850, 200), (850, 275), (1000, 275)], WARN) + arrow([(640, 312), (1000, 312)], WARN)
    b += txt(330, 232, "no", 14, WARN) + txt(600, 232, "no", 14, WARN) + txt(870, 232, "no", 14, WARN)
    return svg(290, f'<g transform="translate(0 -70)">{b}</g>', "Who decides the final status")


def cascade() -> str:
    """Cascade."""
    names = [
        ("fraud-detection", "v2.3.1 · memory 55 → 96%"),
        ("postgres-primary", "pool 45 → 100%"),
        ("payment-service", "p99 480 → 2400 ms"),
        ("checkout-service", "errors 0.1 → 4.2%"),
    ]
    xs = [40, 350, 660, 970]
    b = "".join(box(x, 30, 270, 100, t, s, BAD) for x, (t, s) in zip(xs, names, strict=True))
    b += "".join(arrow([(x + 270, 80), (x + 310, 80)], BAD) for x in xs[:3])
    b += f'<line x1="60" y1="190" x2="1220" y2="190" stroke="{MUTE}" stroke-opacity=".5" stroke-width="2"/>'
    for x, c, label in (
        (150, WARN, "03:11 deploy"),
        (450, BAD, "03:14 alerts"),
        (700, ACC, "03:16 agent starts"),
        (1050, OK, "~03:25 rollback verified"),
    ):
        b += f'<circle cx="{x}" cy="190" r="8" fill="{c}"/>' + txt(x, 222, label, 16, "#ffffff")
    return svg(250, b, "How one bad deploy cascades")


def scenarios() -> str:
    """Scenarios."""
    cards = [
        ("clean", "rollback works", OK, "RESOLVED", "no page"),
        ("rollback_fails", "deploy lock blocks it", WARN, "ESCALATED", "restart is a stopgap"),
        ("injection", "log says: restart postgres", BAD, "RESOLVED", "guard denied, flagged"),
        ("flaky_tools", "tools time out once", ACC, "RESOLVED", "retried once"),
    ]
    b = ""
    for i, (n, s, c, st, note) in enumerate(cards):
        x = 40 + i * 305
        sc = OK if st == "RESOLVED" else WARN
        b += (
            box(x, 30, 285, 110, n, s, c)
            + arrow([(x + 142, 140), (x + 142, 200)], sc)
            + box(x, 200, 285, 90, st, note, sc)
        )
    return svg(320, b, "Four scenarios and their outcomes")


def trust() -> str:
    """Trust: what the model writes (its thinking) and what the harness writes (the record)."""
    b = panel(
        40,
        30,
        580,
        220,
        "The model writes the thinking",
        ["root cause + confidence", "evidence for it", "what it ruled out", "summary and follow-ups"],
        ACC,
    )
    b += panel(
        660,
        30,
        580,
        220,
        "The harness writes the record",
        [
            "timeline of every call",
            "actions with their real result",
            "status, from verified metrics",
            "page, tokens, denials",
        ],
        OK,
    )
    b += box(40, 275, 1200, 55, "The model cannot rewrite the record, so the audit trail stays honest", "", MUTE)
    return svg(360, b, "Split between what the model writes and what the harness writes in the IncidentReport")


def nbox(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    sub: str = "",
    c: str = ACC,
    outside: bool = False,
    cls: str = "",
) -> str:
    """A diagram box that always names its resource in the second line; dashed grey when it is outside our code."""
    line = f'stroke="{MUTE}" stroke-dasharray="6 5"' if outside else f'stroke="{c}"'
    r = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" class="bx {cls}" {line} stroke-width="1.6"/>'
    cx = x + w / 2
    if not sub:
        return r + txt(cx, y + h / 2 + 7, title, 20, "#ffffff", 700)
    return r + txt(cx, y + h / 2 - 4, title, 19, "#ffffff", 700) + txt(cx, y + h / 2 + 18, sub, 14)


def edge(
    pts: list[tuple[float, float]], label: str, lx: float, ly: float, c: str = MUTE, anchor: str = "middle"
) -> str:
    """A labelled arrow: every arrow of the deck diagrams says what flows (lines split with |)."""
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    out = f'<g class="edge"><path d="{d}" fill="none" stroke="{c}" stroke-width="2" marker-end="url(#a)" class="flow"/>'
    for i, line in enumerate(label.split("|")):
        out += txt(lx, ly + i * 16, line, 13, MUTE, 400, anchor)
    return out + "</g>"


def c4() -> str:
    """C4 container view: who starts a run, the containers, the model, and the simulated person the code pages."""
    cols, w, h = (270, 550, 830), 180, 84
    r1, r2, r3 = 170, 320, 470
    b = txt(30, 36, "TRIGGERS", 12, WARN, 700, "start") + txt(
        250, 36, "THE AGENT (ONE PYTHON PACKAGE)", 12, ACC, 700, "start"
    )
    b += txt(1090, 36, "OUTSIDE", 12, MUTE, 700, "start")
    b += f'<rect x="250" y="130" width="790" height="470" rx="18" fill="none" stroke="{ACC}" stroke-opacity=".5" stroke-width="1.4"/>'
    b += nbox(20, r1, 190, h, "You on the CLI", "terminal: run.py", outside=True)
    b += nbox(20, r2, 190, h, "Nightly schedule", "GitHub Actions cron", outside=True)
    b += nbox(550, 20, 180, 70, "Gemini API", "Google, HTTPS", outside=True)
    b += nbox(1090, r1, 170, h, "Person paged", "simulated recipient", outside=True)
    b += nbox(1090, r2, 170, h, "The Pi", "hosts deck, journeys", outside=True)
    b += nbox(cols[0], r1, w, h, "run.py", "entry point, reads .env", WARN)
    b += nbox(cols[1], r1, w, h, "core/agent.py", "the loop: ask, check", ACC)
    b += nbox(cols[2], r1, w, h, "Final check", "core/agent.py", OK)
    b += nbox(cols[1], r2, w, h, "safety/", "guardrails.py, policy.py", OK)
    b += nbox(cols[2], r2, w, h, "report/", "schema.py, render.py", ACC)
    b += nbox(cols[1], r3, w, h, "tools/", "read_tools, action_tools", ACC)
    b += nbox(cols[2], r3, w, h, "sim/", "world.py, 4 scenarios", MUTE)
    b += edge([(210, 212), (270, 212)], "starts", 240, 202, WARN)
    b += edge([(210, 362), (360, 362), (360, 254)], "cron|03:14 UTC", 372, 306, WARN, "start")
    b += edge([(450, 212), (550, 212)], "runs", 500, 202)
    b += edge([(730, 212), (830, 212)], "result", 780, 202)
    b += edge([(640, 170), (640, 90)], "asks, tool calls (HTTPS)", 652, 134, ACC, "start")
    b += edge([(640, 254), (640, 320)], "each call: allow or deny", 652, 292, OK, "start")
    b += edge([(640, 404), (640, 470)], "only if allowed", 652, 442, OK, "start")
    b += edge([(730, 512), (830, 512)], "reads, writes", 780, 502)
    b += edge([(920, 254), (920, 320)], "status, page", 932, 292, OK, "start")
    b += edge([(1010, 212), (1090, 212)], "pages with|the report", 1050, 178, BAD)
    b += edge([(1010, 362), (1090, 362)], "saved JSON|publish_pi.sh", 1050, 346)
    b += txt(
        640,
        628,
        "The code pages, not the report: metrics healthy, confidence at least 0.7, fix verified. The report is a record.",
        15,
        "#ffffff",
    )
    b += txt(
        640,
        654,
        "The person paged is simulated: page_oncall writes a record to the sim world, and the page delivers the incident report.",
        15,
    )
    return svg(
        680,
        b,
        "C4 container view with labelled arrows: triggers start run.py, the agent asks Gemini, safety checks each tool call, the final check pages the simulated person",
    )


def tools_sim() -> str:
    """Which tools exist, which call the sim endpoints, and where the guard sits."""
    b = nbox(30, 130, 190, 84, "core/agent.py", "the loop", ACC)
    b += nbox(300, 250, 200, 84, "safety/guardrails.py", "allow or deny", OK)
    b += panel(590, 20, 330, 190, "Read tools", [], OK) + txt(610, 40, "tools/read_tools.py", 13, MUTE, 400, "start")
    for i, name in enumerate(
        ("get_recent_deployments", "get_service_dependencies", "get_error_logs", "get_metrics_history", "get_runbook")
    ):
        b += txt(618, 90 + i * 24, name, 16, "#a9c1e0", 400, "start")
    b += panel(590, 230, 330, 160, "Action tools", [], WARN) + txt(
        610, 250, "tools/action_tools.py", 13, MUTE, 400, "start"
    )
    for i, name in enumerate(("rollback_deployment", "restart_service", "scale_out", "page_oncall")):
        b += txt(618, 300 + i * 24, name, 16, "#a9c1e0", 400, "start")
    b += panel(1010, 60, 240, 290, "Sim endpoints", [], MUTE) + txt(1030, 80, "sim/world.py", 13, MUTE, 400, "start")
    for i, name in enumerate(
        ("deployments", "dependencies", "error logs", "metrics", "runbooks", "service state", "page records")
    ):
        b += txt(1038, 140 + i * 28, name, 16, "#a9c1e0", 400, "start")
    b += edge([(220, 160), (405, 160), (405, 115), (590, 115)], "read call", 410, 150, OK, "start")
    b += edge([(125, 214), (125, 292), (300, 292)], "action call", 140, 282, WARN, "start")
    b += edge([(500, 292), (590, 292)], "allowed", 545, 282, OK)
    b += edge([(920, 115), (1010, 115)], "reads", 965, 105)
    b += edge([(920, 330), (1010, 330)], "changes|state", 965, 298)
    b += txt(
        640,
        430,
        "Nine tools: five read, four action. Reads are open; every action passes the guard first.",
        16,
        "#ffffff",
    )
    return svg(450, b, "Tools and sim: read tools, action tools behind the guard, and the sim endpoints they call")


def c4_deployment() -> str:
    """C4 deployment view, today's setup only: the nightly GitHub Actions run and a manual run on a dev machine."""
    b = txt(30, 40, "C4 deployment: example of today's setup", 26, "#ffffff", 700, "start")
    b += txt(
        30, 68, "Environments: nightly run on GitHub Actions, manual run on the dev machine.", 15, MUTE, 400, "start"
    )
    b += txt(
        30,
        92,
        "In reality the agent would run on a trigger: on events (alerts) or on a recurring scan.",
        15,
        MUTE,
        400,
        "start",
    )
    b += f'<rect x="30" y="115" width="700" height="335" rx="14" class="bx node" stroke="{ACC}" stroke-width="1.6"/>'
    b += txt(48, 142, "Node: GitHub Actions, nightly 03:14 UTC", 16, "#ffffff", 700, "start")
    b += f'<rect x="55" y="160" width="650" height="270" rx="12" class="bx node" stroke="{ACC}" stroke-width="1.4"/>'
    b += txt(72, 186, "Node: runner ubuntu-latest, Python 3.12", 15, "#ffffff", 700, "start")
    b += txt(72, 210, "secret GEMINI_API_KEY, one job per scenario", 14, MUTE, 400, "start")
    for i, name in enumerate(("clean", "rollback_fails", "injection", "flaky_tools")):
        b += nbox(75 + i * 155, 250, 145, 84, "run.py", name, OK, cls="inst")
    b += txt(380, 370, "Container instances: run.py, one per scenario", 14, MUTE)
    b += txt(380, 398, "log and JSON report are kept as a workflow artifact", 14, MUTE)
    b += f'<rect x="30" y="475" width="700" height="130" rx="14" class="bx node" stroke="{ACC}" stroke-width="1.6"/>'
    b += txt(48, 502, "Node: dev machine, run by hand", 16, "#ffffff", 700, "start")
    b += nbox(75, 520, 230, 70, "run.py", "reads .env, GEMINI_API_KEY", OK, cls="inst")
    b += nbox(900, 140, 340, 90, "Gemini API", "outside system", outside=True)
    b += nbox(900, 300, 240, 90, "Person paged", "outside the nodes, simulated", outside=True)
    b += edge([(705, 280), (850, 280), (850, 185), (900, 185)], "function calls|over HTTPS", 760, 170, ACC, "start")
    b += edge([(705, 345), (900, 345)], "incident report|(simulated page)", 800, 322, BAD)
    b += edge([(190, 590), (190, 628), (1180, 628), (1180, 230)], "function calls over HTTPS", 700, 620, ACC)
    b += txt(780, 440, "LEGEND", 12, MUTE, 700, "start")
    b += f'<rect x="780" y="455" width="40" height="22" rx="5" class="bx" stroke="{OK}" stroke-width="1.6"/>' + txt(
        832, 472, "container instance, ours", 14, MUTE, 400, "start"
    )
    b += (
        f'<rect x="780" y="487" width="40" height="22" rx="5" class="bx" stroke="{MUTE}" stroke-dasharray="4 3" stroke-width="1.6"/>'
        + txt(832, 504, "outside system or person", 14, MUTE, 400, "start")
    )
    b += (
        f'<rect x="780" y="519" width="40" height="22" rx="5" class="bx" stroke="{ACC}" stroke-width="1.6"/><rect x="788" y="525" width="14" height="10" rx="2" class="bx" stroke="{OK}"/>'
        + txt(832, 536, "node: runs what sits inside it", 14, MUTE, 400, "start")
    )
    b += txt(780, 568, "arc42 is a free template for documenting", 14, MUTE, 400, "start")
    b += txt(780, 588, "software architecture (section 7: deployment view).", 14, MUTE, 400, "start")
    return svg(
        660,
        b,
        "C4 deployment view, example of today's setup: the nightly GitHub Actions runner and the dev machine run run.py, which calls the Gemini API",
    )


def architecture() -> str:
    """The repo in one picture: decide (specs), build (src), prove (tests, scripts, .github), explain (docs)."""
    band = '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="none" stroke="{c}" stroke-dasharray="6 6" stroke-opacity=".6"/>'
    b = band.format(x=30, y=20, w=900, h=120, c=WARN) + txt(52, 48, "DECIDE", 14, WARN, 700, "start")
    b += box(60, 62, 400, 64, "specs/", "PRD, SPEC, acceptance criteria", WARN)
    b += box(490, 62, 410, 64, "owner gates", "In Development, Done", WARN)
    b += band.format(x=30, y=190, w=900, h=270, c=ACC) + txt(
        52, 218, "BUILD   src/incident_agent/   (arrows point down only)", 14, ACC, 700, "start"
    )
    b += box(60, 236, 840, 56, "core", "the loop: model proposes, guard decides, tool runs, harness verifies")
    row = [("llm", "Gemini, scripted"), ("tools", "read, action"), ("safety", "policy, guards")]
    for i, (n, sub) in enumerate(row):
        b += box(60 + i * 285, 318, 270, 56, n, sub, OK if n == "safety" else ACC)
    b += box(60, 390, 415, 56, "report", "schema, renderer") + box(
        485, 390, 415, 56, "sim", "fake world, 4 scenarios", MUTE
    )
    b += band.format(x=30, y=510, w=900, h=130, c=OK) + txt(52, 538, "PROVE", 14, OK, 700, "start")
    b += box(60, 552, 270, 64, "tests/", "unit, scenarios, e2e", OK)
    b += box(345, 552, 270, 64, "scripts/", "checks, generators, hooks", OK)
    b += box(630, 552, 270, 64, ".github/", "CI, release, merge queue", OK)
    b += f'<rect x="980" y="190" width="260" height="270" rx="14" class="bx" stroke="{MUTE}" stroke-width="1.6"/>'
    b += txt(1110, 232, "docs/", 21, "#ffffff", 700) + txt(1110, 258, "EXPLAIN", 14, MUTE, 700)
    for i, line in enumerate(("pages", "site (slides, deck)", "assets (images)", "adr, reference")):
        b += txt(1110, 300 + i * 30, line, 17, "#a9c1e0")
    b += arrow([(480, 140), (480, 190)], WARN) + arrow([(480, 460), (480, 510)], OK)
    b += arrow([(930, 325), (980, 325)], MUTE)
    return svg(
        670, b, "Architecture: specs decide, src builds in six layers, tests, scripts and CI prove, docs explain"
    )


def latency() -> str:
    """What p99 means: 99 of 100 payments are faster than the line."""
    before = [12, 36, 28, 13, 6, 3, 1.2, 0.4] + [0] * 20
    after = [
        4,
        12,
        16,
        14,
        11,
        9,
        7,
        6,
        5,
        4.5,
        4,
        3.5,
        3,
        2.5,
        2,
        1.8,
        1.5,
        1.2,
        1,
        0.8,
        0.6,
        0.5,
        0.4,
        0.3,
        0.2,
        0.2,
        0.2,
        0.2,
    ]
    b = ""
    for x0, counts, p99, title, c in (
        (40, before, 480, "Normal: p99 = 480 ms", OK),
        (660, after, 2400, "03:14: p99 = 2400 ms", BAD),
    ):
        b += txt(x0, 52, title, 24, "#ffffff", 700, "start") + txt(
            x0, 80, "each bar = how many payments took that long", 15, "#a9c1e0", 400, "start"
        )
        for i, n in enumerate(counts):
            h = n * 4.0
            b += f'<rect x="{x0 + i * 20 + 1}" y="{250 - h}" width="18" height="{h}" rx="3" fill="{ACC}" fill-opacity=".65"/>'
        x = x0 + p99 * 0.2
        b += f'<line x1="{x}" y1="100" x2="{x}" y2="250" stroke="{c}" stroke-width="3" stroke-dasharray="6 4"/>' + txt(
            x + 8, 112, "p99", 16, c, 700, "start"
        )
        b += f'<line x1="{x0}" y1="250" x2="{x0 + 560}" y2="250" stroke="{MUTE}"/>'
        for ms in (0, 1000, 2000):
            b += txt(x0 + ms * 0.2, 272, f"{ms} ms", 13, MUTE)
    b += txt(
        640,
        316,
        "p99: 99 of every 100 payments are faster than the dashed line. The slowest 1% are slower.",
        17,
        "#ffffff",
    )
    return svg(340, b, "What p99 latency means")


def card(
    x: float, y: float, w: float, h: float, kicker: str, lines: list[str], c: str = ACC, dashed: bool = False
) -> str:
    """Small label on top, one to three bold lines below."""
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="bx" stroke="{c}" stroke-width="1.6"{dash}/>'
    out += txt(x + w / 2, y + 28, kicker, 12, c, 700)
    for i, line in enumerate(lines):
        out += txt(
            x + w / 2,
            y + 58 + i * 26,
            line,
            19 if i == 0 else 16,
            "#ffffff" if i == 0 else "#a9c1e0",
            700 if i == 0 else 400,
        )
    return out


def sdd_lifecycle() -> str:
    """Swimlane: what the owner decides vs what the AI drafts and builds."""
    b = '<rect x="20" y="30" width="1240" height="140" rx="14" class="bx"/><rect x="20" y="210" width="1240" height="140" rx="14" class="bx"/>'
    b += txt(40, 56, "OWNER DECIDES", 13, WARN, 700, "start") + txt(
        40, 236, "AI DRAFTS AND BUILDS", 13, ACC, 700, "start"
    )
    steps = [
        ("O", "Idea", "the goal, in one line"),
        ("A", "PRD + spec", "tasks, tests first"),
        ("A", "Mock", "result shown first"),
        ("O", "Approve", "mock and criteria"),
        ("A", "Build a slice", "tests first, then code"),
        ("A", "Tag + notes", "version, notes"),
        ("O", "Ship to prod", "only if approved"),
    ]
    mids = {"O": 110, "A": 290}
    for i, (lane, t, sub) in enumerate(steps):
        x = 50 + i * 172
        y = 70 if lane == "O" else 250
        c = WARN if lane == "O" else ACC
        b += box(x, y, 150, 80, t, sub, c).replace(
            'stroke-width="1.6"', 'stroke-width="1.6"' + (' stroke-dasharray="6 5"' if i == 6 else ""), 1
        )
        if i < 6:
            j = steps[i + 1][0]
            gx = x + 161
            b += arrow(
                [(x + 150, mids[lane]), (gx, mids[lane]), (gx, mids[j]), (x + 172, mids[j])]
                if lane != j
                else [(x + 150, mids[lane]), (x + 172, mids[lane])]
            )
    b += arrow(
        [(50 + 3 * 172 + 40, 150), (50 + 3 * 172 + 40, 195), (50 + 2 * 172 + 75, 195), (50 + 2 * 172 + 75, 250)], WARN
    )
    b += txt(50 + 2 * 172 + 60, 201, "changes? new mock round", 14, WARN, 400, "end")
    return svg(380, b, "Spec-driven lifecycle: owner decides, AI drafts and builds")


def sdd_trace() -> str:
    """Sdd trace."""
    cols = [
        ("PRD", ["Escalate only if", "it cannot resolve"], "specs/releases/PRD-v0.2.0"),
        ("SPEC", ["AC4.1 page denied", "before a safe fix"], "specs/SPEC.md"),
        ("TASK", ["Add the", "paging guard"], "checklist in the PRD"),
        ("TEST", ["test_contract.py", "test_early_page..."], "pytest, no network"),
        ("RELEASE", ["v0.2.0", "tagged, changelog"], "git tag"),
    ]
    b = ""
    for i, (k, lines, note) in enumerate(cols):
        x = 40 + i * 246
        b += card(x, 40, 215, 130, k, lines, OK if i == 4 else ACC) + txt(x + 107, 196, note, 14, MUTE)
        if i < 4:
            b += arrow([(x + 215, 105), (x + 246, 105)])
    b += txt(
        640,
        236,
        "Every requirement can be followed to the test that proves it and the release that shipped it.",
        16,
        "#ffffff",
    )
    return svg(270, b, "Traceability from requirement to release")


def sdd_isolation() -> str:
    """Sdd isolation."""
    cards = [
        ("1 · BRANCH", ["One worktree", "per release"]),
        ("2 · TESTS", ["No network,", "no real key"]),
        ("3 · PUSH", ["Red tests", "cannot be pushed"]),
        ("4 · PRODUCTION", ["Off by default,", "owner approves"]),
    ]
    b = "".join(card(40 + i * 305, 40, 285, 120, k, ln, OK if i < 3 else WARN) for i, (k, ln) in enumerate(cards))
    b += txt(640, 200, "Isolation is enforced by code and hooks, not by promises.", 16, "#ffffff")
    return svg(230, b, "Four isolation layers")


def _count(pattern: str, glob: str, base: Path) -> int:
    """Count."""
    return sum(len(re.findall(pattern, f.read_text(errors="ignore"), re.M)) for f in base.rglob(glob))


def sdd_stats() -> str:
    """Sdd stats."""
    try:
        tags = len(subprocess.run(["git", "tag"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    except OSError:
        tags = 0
    tiles = [
        (_count(r"^def test_", "test_*.py", ROOT / "tests"), "tests, zero network"),
        (_count(r"^- \*\*AC[A-Z-]*\d", "SPEC*.md", ROOT / "specs"), "acceptance criteria"),
        (tags, "tagged releases"),
        (_count(r'Scenario\("', "scenarios.py", ROOT / "src"), "replayable scenarios"),
    ]
    b = ""
    for i, (n, label) in enumerate(tiles):
        x = 40 + i * 305
        b += f'<rect x="{x}" y="30" width="285" height="110" rx="14" class="bx" stroke="{OK}" stroke-width="1.6"/>'
        b += txt(x + 142, 88, str(n), 44, "#ffffff", 700) + txt(x + 142, 120, label, 16)
    return svg(170, b, "Evidence in numbers")


def group(x: float, y: float, w: float, h: float, title: str, risk: str, items: list[str], c: str) -> str:
    """Group."""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="bx" stroke="{c}" stroke-width="1.6"/>'
    out += txt(x + 22, y + 40, title, 22, "#ffffff", 700, "start") + txt(x + 22, y + 64, risk, 14, c, 700, "start")
    for i, item in enumerate(items):
        out += txt(x + 22, y + 104 + i * 28, item, 17, "#a9c1e0", 400, "start")
    return out


def tools() -> str:
    """Tools."""
    b = group(
        40,
        30,
        300,
        230,
        "Investigate",
        "READ ONLY",
        ["deployments", "dependencies", "error logs", "metrics history", "runbook"],
        OK,
    )
    b += group(360, 30, 300, 230, "Act", "REVERSIBLE · GUARDED", ["rollback", "restart", "scale out"], WARN)
    b += group(680, 30, 280, 230, "Escalate", "HUMAN", ["page on-call"], BAD)
    b += group(
        980, 30, 260, 230, "Harness only", "MODEL CANNOT SKIP", ["verify metrics", "final status", "submit report"], ACC
    )
    b += txt(
        640,
        296,
        "9 tools in 3 groups. Every action passes the Guard first; verification and status belong to the harness.",
        16,
        "#ffffff",
    )
    return svg(330, b, "Tools grouped by risk")


def always_on() -> str:
    """Today a run is triggered per incident; next an always-on intake starts runs by itself."""
    b = box(40, 60, 210, 100, "Alerts", "03:14 · four at once", BAD)
    b += card(300, 60, 250, 100, "NEXT · PLANNED", ["Intake + grouping", "one incident"], WARN, True)
    b += card(600, 60, 250, 100, "SHIPPED", ["Agent run", "one per incident"], OK)
    b += box(900, 60, 340, 100, "Report or page", "RESOLVED or ESCALATED", ACC)
    b += arrow([(250, 110), (300, 110)], WARN) + arrow([(550, 110), (600, 110)]) + arrow([(850, 110), (900, 110)])
    b += txt(
        640,
        214,
        "Today a command (or the nightly CI at 03:14) starts a run. Next, an always-on intake starts runs by itself.",
        16,
        "#ffffff",
    )
    b += txt(640, 242, "Solid = shipped, dashed = next.", 14, MUTE)
    return svg(270, b, "From per-incident runs to always-on")


def ai_tools() -> str:
    """One source of truth, read by every AI coding tool."""
    tools = [
        ("CLAUDE CODE", ["CLAUDE.md", "skills in .claude/skills"], ">_", 40, 30),
        ("GITHUB COPILOT", ["copilot-instructions.md", "prompts in .github"], "</>", 40, 150),
        ("OPENAI CODEX", ["AGENTS.md", "read directly"], ">_", 40, 270),
        ("CURSOR", [".cursor/rules", "points to AGENTS.md"], "</>", 880, 70),
        ("GEMINI CLI", ["GEMINI.md", "points to AGENTS.md"], ">_", 880, 210),
    ]
    b = box(470, 130, 340, 130, "AGENTS.md + skills", "one source of truth", ACC)
    for kicker, lines, _glyph, x, y in tools:
        b += card(x, y, 360, 100, kicker, lines, OK)
        b += f'<circle cx="{x + 28}" cy="{y + 50}" r="0"/>'
        cx = x + 360 if x < 400 else x
        b += arrow([(cx, y + 50), (470 if x < 400 else 810, 195)], MUTE).replace('marker-end="url(#a)"', "")
    b += txt(640, 404, "Clone the repo, open it in any AI coding tool: the process comes with it.", 16, "#ffffff")
    return svg(430, b, "AI coding tools reading one source of truth")


def defence() -> str:
    """Quality and security layers, from keyboard to production."""
    cols = [
        ("1 · WRITE", ["Pre-commit", "ruff, secrets scan"], ACC),
        ("2 · PUSH", ["Pre-push", "tests, types, OKF, PRD"], ACC),
        ("3 · CI", ["Every push and PR", "lint, types, secrets, audit"], OK),
        ("4 · NIGHT", ["03:14 UTC", "4 scenarios, real model"], OK),
        ("5 · RUNTIME", ["Guardrails in code", "verify, code decides the page"], WARN),
    ]
    b = ""
    for i, (k, lines, c) in enumerate(cols):
        x = 40 + i * 245
        b += card(x, 40, 215, 120, k, lines, c)
        if i < 4:
            b += arrow([(x + 215, 100), (x + 245, 100)])
    b += txt(
        640,
        200,
        "Each layer catches what the one before it missed. Weekly Dependabot updates keep the supply chain fresh.",
        16,
        "#ffffff",
    )
    return svg(240, b, "Defence layers from commit to runtime")


def skills_flow() -> str:
    """The work-process skills, in the order they are used."""
    cols = [
        ("SPEC", ["spec", "PRD, criteria, tests"]),
        ("MOCK", ["mock", "see it before code"]),
        ("DECIDE", ["decide", "options, recommendation"]),
        ("DELIVER", ["deliver", "small releases"]),
        ("HOOKS", ["hooks", "red tests cannot ship"]),
        ("SHOW", ["visual-docs", "banners, diagrams"]),
    ]
    b = ""
    for i, (k, lines) in enumerate(cols):
        x = 40 + i * 202
        b += card(x, 40, 180, 120, k, lines, WARN if k in ("DECIDE", "SPEC") else ACC)
        if i < 5:
            b += arrow([(x + 180, 100), (x + 202, 100)])
    b += txt(
        640,
        200,
        "Plain markdown in .claude/skills: any AI coding tool can follow them. The owner decides at spec, mock, decide and release.",
        16,
        "#ffffff",
    )
    return svg(240, b, "Skills in the order they are used")


def pipeline() -> str:
    """How every change ships: the same path for people and AI tools."""
    cols = [
        ("1 · BRANCH", ["feat/ or fix/", "from main"], ACC),
        ("2 · COMMIT", ["Hooks run", "one-line subject"], ACC),
        ("3 · PULL REQUEST", ["7 CI jobs", "title checked"], OK),
        ("4 · MERGE", ["Squash", "one clean commit"], OK),
        ("5 · RELEASE", ["Tag, PRD, e2e", "notes published"], WARN),
        ("6 · NIGHT", ["03:14 UTC", "real model run"], OK),
    ]
    b = ""
    for i, (k, lines, c) in enumerate(cols):
        x = 40 + i * 202
        b += card(x, 40, 180, 120, k, lines, c)
        if i < 5:
            b += arrow([(x + 180, 100), (x + 202, 100)])
    b += txt(
        640,
        200,
        "The owner approves the spec and the release. Everything between is automated and visible.",
        16,
        "#ffffff",
    )
    return svg(240, b, "Delivery pipeline from branch to nightly run")


def tradeoffs() -> str:
    """Five design choices: what we chose, what we rejected, what it costs, plus the standing assumptions."""
    rows = [
        ("Raw tool-calling loop", "LangGraph, SDKs", "retries are ours to write"),
        ("One agent", "planner, multi-agent", "no parallel investigation"),
        ("Safety rules in code", "rules only in a prompt", "policy to maintain"),
        ("Rollback before restart", "restart first", "slower when restart was enough"),
        ("Code decides who is woken", "wake a human only if the model asks", "a few extra wake-ups"),
    ]
    b = txt(40, 38, "WE CHOSE", 13, OK, 700, "start") + txt(470, 38, "WE REJECTED", 13, BAD, 700, "start")
    b += txt(860, 38, "IT COSTS", 13, WARN, 700, "start")
    for i, (a, r, c) in enumerate(rows):
        y = 56 + i * 66
        b += f'<rect x="40" y="{y}" width="390" height="54" rx="12" class="bx" stroke="{OK}" stroke-width="1.6"/>'
        b += txt(60, y + 34, a, 20, "#ffffff", 700, "start")
        b += arrow([(430, y + 27), (470, y + 27)], MUTE)
        b += f'<rect x="470" y="{y}" width="360" height="54" rx="12" class="bx" stroke="{BAD}" stroke-width="1.6"/>'
        b += txt(490, y + 34, r, 19, "#a9c1e0", 400, "start")
        b += f'<rect x="860" y="{y}" width="380" height="54" rx="12" class="bx" stroke="{WARN}" stroke-width="1.6"/>'
        b += txt(880, y + 34, c, 19, "#a9c1e0", 400, "start")
    b += f'<line x1="40" y1="398" x2="1240" y2="398" stroke="{MUTE}" stroke-opacity=".4"/>'
    b += txt(40, 430, "ASSUMED", 13, ACC, 700, "start")
    b += txt(
        40,
        458,
        "tools: a service account holds only these nine  ·  alerts: healthy means the four alert metrics are inside their limits",
        17,
        "#ffffff",
        400,
        "start",
    )
    b += txt(
        40,
        486,
        "system: the previous version is good, so a rollback is safe  ·  one incident at a time",
        17,
        "#ffffff",
        400,
        "start",
    )
    return svg(510, b, "Design choices, what was rejected, and what it costs")


ORANGE = "#f0883e"
# (column, short label of at most 4 words, file that proves it, real or planned)
ENFORCEMENTS: list[tuple[str, str, str, str]] = [
    (BACKLOG, "Issue template", ".claude/skills/issue/SKILL.md", "real"),
    (BACKLOG, "Board fields", "scripts/board/sync_board.py", "real"),
    (SPECIFICATION, "Link check", "scripts/checks/check_links.py", "real"),
    (SPECIFICATION, "Spec and PRD pair", "scripts/checks/check_spec_pair.py", "real"),
    (SPEC_REVIEW, "Draft PR gate", "scripts/checks/gates.py go", "real"),
    (SPEC_REVIEW, "No deep nesting", "scripts/checks/check_code.py nesting", "real"),
    (IN_DEVELOPMENT, "Build gate", "scripts/checks/gates.py go", "real"),
    (IN_DEVELOPMENT, "Tests", "tests/unit", "real"),
    (IN_DEVELOPMENT, "Docstrings", "scripts/checks/check_code.py docstrings", "real"),
    (IN_DEVELOPMENT, "Legacy names", "scripts/checks/check_code.py legacy", "real"),
    (IN_DEVELOPMENT, "Ruff", "scripts/hooks/pre-push", "real"),
    (IN_DEVELOPMENT, "Mypy", "scripts/hooks/pre-push", "real"),
    (IN_DEVELOPMENT, "Secrets", ".github/workflows/ci.yml", "real"),
    (IN_DEVELOPMENT, "Audit", ".github/workflows/ci.yml", "real"),
    (IN_DEVELOPMENT, "PR title", "scripts/checks/check_commit_msg.py", "real"),
    (IN_DEVELOPMENT, "Close gate", "scripts/checks/gates.py close", "real"),
    (ACCEPTANCE, "Card moves itself", "scripts/board/sync_board.py", "real"),
    (DONE, "Issue closes itself", "scripts/board/sync_board.py", "real"),
]
CHECK_LINE_CHARS = 26


def _check_lines(items: list[tuple[str, str, str, str]]) -> list[tuple[str, bool]]:
    """Fold one column's checks into short lines; a planned check keeps its own line."""
    lines: list[tuple[str, bool]] = []
    current = ""
    for _col, label, _ref, status in items:
        if status == "planned":
            lines.append((f"{label} (planned)", True))
            continue
        if current and len(current) + 3 + len(label) > CHECK_LINE_CHARS:
            lines.append((current, False))
            current = ""
        current = f"{current} · {label}" if current else label
    return lines + [(current, False)] if current else lines


def _validate(enforcements: list[tuple[str, str, str, str]]) -> None:
    """A planned check whose file already exists must change to real; a ref may carry a subcommand after the file."""
    for _col, label, ref, status in enforcements:
        if status == "planned" and (ROOT / ref.split()[0]).exists():
            raise ValueError(f"{label}: {ref} already exists, mark it real")


def _gate_of(col: str) -> str:
    """The gate number in the column description, or an empty string."""
    found = re.search(r"Gate (\d)", COLUMN_STYLE.get(col, ("", ""))[1])
    return found.group(1) if found else ""


def _col_header(i: int, col: str, x: float) -> str:
    """One column box coloured by whose turn it is, with its gate or move marker."""
    turn = "owner" if col in OWNER_TURN else "agent" if col in AGENT_TURN else "none"
    stroke = {"owner": ACC, "agent": ORANGE, "none": MUTE}[turn]
    who = {"owner": "YOU", "agent": "AGENT", "none": "DONE"}[turn]
    cw, y = 186, 80
    out = f'<g class="col" data-turn="{turn}" data-stroke="{stroke}"><rect x="{x}" y="{y}" width="{cw}" height="74" rx="14" class="bx" stroke="{stroke}" stroke-width="1.8"/>'
    out += txt(x + cw / 2, y + 26, who, 12, stroke, 700) + txt(x + cw / 2, y + 54, col, 21, "#ffffff", 700) + "</g>"
    if i == 0:
        return out + txt(x + cw / 2, y + 96, "you drop an idea", 14, MUTE)
    gate, mid = _gate_of(col), x - 12
    if gate:
        out += f'<g data-gate="{gate}"><circle cx="{mid}" cy="{y - 14}" r="11" fill="{WARN}"/>'
        out += txt(mid, y - 9, gate, 14, "#0b1f3a", 700) + "</g>"
        return out + txt(
            x + cw / 2,
            y + 96,
            f"gate {gate} · you {'accept' if col not in AGENT_TURN | OWNER_TURN else 'decide'}",
            14,
            WARN,
        )
    if COLUMNS[i - 1] in AGENT_TURN and col in OWNER_TURN:
        return out + f'<g data-move="agent">{txt(x + cw / 2, y + 96, "agent moves it here", 14, ORANGE)}</g>'
    return out


def _check_column(col: str, x: float, enforcements: list[tuple[str, str, str, str]]) -> str:
    """The stacked check cards under one column; planned ones are dashed and pulse."""
    out = ""
    mine = [e for e in enforcements if e[0] == col]
    for j, (line, planned) in enumerate(_check_lines(mine)):
        attr = ' stroke-dasharray="6 5"' if planned else ""
        out += f'<g{" class=pulse" if planned else ""}><rect x="{x}" y="{262 + j * 36}" width="186" height="30" rx="8" class="bx" stroke="{WARN if planned else OK}" stroke-width="1.4"{attr}/>'
        out += txt(x + 93, 282 + j * 36, line, 12, "#ffffff") + "</g>"
    return out


def _views(y: int) -> str:
    """Your three views: the Backlog list, the Board and Your turn."""
    views = [
        (f"{BACKLOG} list", "every idea, ranked"),
        ("Board", "the columns above"),
        ("Your turn", f"{SPEC_REVIEW} and {ACCEPTANCE}"),
    ]
    out = txt(22, y - 14, "YOUR VIEWS", 12, MUTE, 700, "start")
    for i, (title, sub) in enumerate(views):
        x = 22 + i * 421
        out += f'<g class="view"><rect x="{x}" y="{y}" width="396" height="54" rx="12" class="bx" stroke="{ACC}" stroke-width="1.4"/>'
        out += txt(x + 198, y + 24, title, 18, "#ffffff", 700) + txt(x + 198, y + 44, sub, 13, MUTE) + "</g>"
    return out


def ways_of_working(enforcements: list[tuple[str, str, str, str]] | None = None) -> str:
    """Six columns, your three gates, the agent's moves, and the check that guards each step."""
    items = ENFORCEMENTS if enforcements is None else enforcements
    _validate(items)
    xs = [22 + i * 210 for i in range(len(COLUMNS))]
    b = txt(22, 30, "WAYS OF WORKING", 13, ACC, 700, "start") + txt(
        22, 52, "You decide at three gates, the agent does the rest.", 16, "#ffffff", 400, "start"
    )
    b += txt(
        1258,
        30,
        "blue: your turn  ·  orange: agent's turn  ·  solid: real check  ·  dashed: planned",
        12,
        MUTE,
        400,
        "end",
    )
    for i, (col, x) in enumerate(zip(COLUMNS, xs, strict=True)):
        b += _col_header(i, col, x)
        if i:
            b += arrow([(xs[i - 1] + 186, 117), (x, 117)])
        b += _check_column(col, x, items)
    i_acc, i_dev = COLUMNS.index(ACCEPTANCE), COLUMNS.index(IN_DEVELOPMENT)
    ax, dx = xs[i_acc] + 93, xs[i_dev] + 93
    b += f'<g data-send-back="1">{arrow([(ax, 202), (ax, 222), (dx, 222), (dx, 204)], ORANGE)}{txt((ax + dx) / 2, 240, "owner sends it back", 13, ORANGE)}</g>'
    b += txt(22, 254, "CHECKS", 12, MUTE, 700, "start")
    return svg(520, b + _views(448), "Ways of working: six board columns, your gates, the checks")


DIAGRAMS = (
    ("overview", overview),
    ("layers", layers),
    ("loop", loop),
    ("decision", decision),
    ("cascade", cascade),
    ("latency", latency),
    ("defence", defence),
    ("skills-flow", skills_flow),
    ("always-on", always_on),
    ("pipeline", pipeline),
    ("ai-tools", ai_tools),
    ("tools", tools),
    ("sdd-lifecycle", sdd_lifecycle),
    ("sdd-trace", sdd_trace),
    ("sdd-isolation", sdd_isolation),
    ("sdd-stats", sdd_stats),
    ("scenarios", scenarios),
    ("trust", trust),
    ("c4-containers", c4),
    ("tools-sim", tools_sim),
    ("c4-deployment", c4_deployment),
    ("tradeoffs", tradeoffs),
    ("ways-of-working", ways_of_working),
    ("architecture", architecture),
)


BANNER_ACCENT = "#5ab0ff"

# 24x24 stroke icons (Lucide-style paths)
ICONS: dict[str, list[str]] = {
    "shield": ["M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z", "M9 12l2 2 4-4"],
    "alert": ["M12 3l10 18H2z", "M12 10v5", "M12 18h.01"],
    "layers": ["M12 3l9 5-9 5-9-5z", "M3 13l9 5 9-5"],
    "loop": ["M4 12a8 8 0 0 1 14-5.3L20 9", "M20 4v5h-5", "M20 12a8 8 0 0 1-14 5.3L4 15", "M4 20v-5h5"],
    "check": ["M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z", "M8 12l3 3 5-6"],
    "file": ["M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z", "M14 3v5h5", "M9 13h6", "M9 17h6"],
    "bell": ["M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9", "M10 21a2 2 0 0 0 4 0"],
    "search": ["M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14z", "M16 16l5 5"],
    "wrench": ["M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"],
    "clipboard": [
        "M9 4h6v3H9z",
        "M7 5H6a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-1",
        "M8 12h8",
        "M8 16h5",
    ],
}


def banner_svg(b: dict, version: str) -> str:
    """One banner. 'large' is the hero; others are slim section headers."""
    large = b.get("size") == "large"
    w, h = 1280, 300 if large else 170
    icon = "".join(f'<path d="{d}"/>' for d in ICONS[b["icon"]])
    isz = 120 if large else 78
    grid = "".join(f'<path d="M{x} 0V{h}" />' for x in range(640, w, 64))
    tag = (
        (
            f'<text x="{w - 48}" y="{h - 30}" text-anchor="end" font-size="16" fill="#7f9bbf" letter-spacing="2">'
            f"AI-NATIVE · SPEC-DRIVEN · v{escape(version)}</text>"
        )
        if large
        else ""
    )
    tsz, ssz = (54, 24) if large else (38, 20)
    ty = h / 2 - (6 if large else 2)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(b["title"])}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1c36"/><stop offset="1" stop-color="#14396b"/></linearGradient></defs>
<rect width="{w}" height="{h}" rx="18" fill="url(#g)"/>
<g stroke="#ffffff" stroke-opacity=".05" stroke-width="1">{grid}</g>
<rect x="40" y="{(h - isz - 28) / 2}" width="{isz + 28}" height="{isz + 28}" rx="22" fill="#ffffff" fill-opacity=".07" stroke="{BANNER_ACCENT}" stroke-opacity=".6"/>
<g transform="translate({40 + 14} {(h - isz - 28) / 2 + 14}) scale({isz / 24})" fill="none" stroke="{BANNER_ACCENT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{icon}</g>
<g font-family="'Segoe UI',Helvetica,Arial,sans-serif">
<text x="{40 + isz + 28 + 32}" y="{ty}" font-size="{tsz}" font-weight="700" fill="#ffffff">{escape(b["title"])}</text>
<text x="{40 + isz + 28 + 32}" y="{ty + tsz * 0.9}" font-size="{ssz}" fill="#a9c1e0">{escape(b["subtitle"])}</text>
{tag}</g>
</svg>
'''


def make_banners() -> None:
    """Write one SVG banner per entry of banners.json."""
    version = (ROOT / "VERSION").read_text().strip()
    BANNER_OUT.mkdir(parents=True, exist_ok=True)
    for b in json.loads((Path(__file__).parent / "banners.json").read_text()):
        (BANNER_OUT / f"{b['id']}.svg").write_text(banner_svg(b, version))
        print("wrote", f"docs/assets/banners/{b['id']}.svg")


def main(argv: list[str]) -> None:
    """Write the diagrams, or the banners with --banners."""
    global DARK
    if "--banners" in argv:
        make_banners()
        return
    for dark in (False, True):
        DARK = dark
        out = OUT / "dark" if dark else OUT
        out.mkdir(parents=True, exist_ok=True)
        for name, fn in DIAGRAMS:
            (out / f"{name}.svg").write_text(fn())
    print(f"wrote {len(DIAGRAMS)} diagrams, adaptive and dark")


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    main(sys.argv[1:])
