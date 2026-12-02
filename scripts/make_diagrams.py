#!/usr/bin/env python3
"""Generate high-level SVG diagrams (no dependencies) into docs/diagrams/. Same visual language as the banners.

Usage: python scripts/make_diagrams.py
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "diagrams"
W = 1280
ACC, OK, BAD, WARN, MUTE = "#5ab0ff", "#4cd08a", "#ff7b72", "#e3b341", "#7f9bbf"
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"


def svg(h: int, body: str, label: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(label)}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1c36"/><stop offset="1" stop-color="#12315c"/></linearGradient>
<marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10z" fill="{MUTE}"/></marker></defs>
<rect width="{W}" height="{h}" rx="18" fill="url(#g)"/>
<g font-family="{FONT}">{body}</g>
</svg>
'''


def txt(x: float, y: float, s: str, size: int = 16, fill: str = "#a9c1e0", weight: int = 400, anchor: str = "middle") -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'


def box(x: float, y: float, w: float, h: float, title: str, sub: str = "", c: str = ACC) -> str:
    cx = x + w / 2
    r = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#ffffff" fill-opacity=".07" stroke="{c}" stroke-width="1.6"/>'
    if not sub:
        return r + txt(cx, y + h / 2 + 7, title, 21, "#ffffff", 700)
    return r + txt(cx, y + h / 2 - 3, title, 21, "#ffffff", 700) + txt(cx, y + h / 2 + 22, sub, 15)


def panel(x: float, y: float, w: float, h: float, title: str, lines: list[str], c: str) -> str:
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#ffffff" fill-opacity=".06" stroke="{c}" stroke-width="1.6"/>'
    out += txt(x + 28, y + 44, title, 24, "#ffffff", 700, "start")
    for i, line in enumerate(lines):
        out += txt(x + 28, y + 86 + i * 32, "• " + line, 18, "#a9c1e0", 400, "start")
    return out


def arrow(pts: list[tuple[float, float]], c: str = MUTE, label: str = "") -> str:
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    out = f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2" marker-end="url(#a)"/>'
    if label:
        (x1, y1), (x2, y2) = pts[0], pts[1]
        out += txt((x1 + x2) / 2, (y1 + y2) / 2 - 8, label, 14, c)
    return out


def overview() -> str:
    b = box(40, 130, 220, 100, "4 alerts", "03:14 UTC", BAD)
    b += '<rect x="330" y="40" width="520" height="280" rx="18" fill="none" stroke="#5ab0ff" stroke-dasharray="6 6" stroke-opacity=".6"/>'
    b += txt(352, 70, "AGENT", 14, ACC, 700, "start")
    b += box(355, 95, 140, 80, "Gemini", "investigates") + box(520, 95, 140, 80, "Guard", "allow / deny", OK)
    b += box(685, 95, 140, 80, "Tools", "9 stubs") + box(685, 215, 140, 80, "Verify", "alert metrics", OK)
    b += arrow([(260, 180), (330, 180)]) + arrow([(495, 135), (520, 135)]) + arrow([(660, 135), (685, 135)])
    b += arrow([(755, 175), (755, 215)]) + arrow([(685, 255), (425, 255), (425, 175)], MUTE)
    b += box(930, 60, 310, 100, "RESOLVED", "verified healthy, no page", OK) + box(930, 200, 310, 100, "ESCALATED", "page on-call + full report", WARN)
    b += arrow([(850, 110), (930, 110)], OK) + arrow([(850, 250), (930, 250)], WARN)
    return svg(360, b, "Overview: alerts to agent to resolved or escalated")


def layers() -> str:
    b = box(40, 30, 1200, 90, "core/   the agent loop", "model proposes · guard decides · tool runs · harness verifies · harness finalizes")
    b += box(40, 170, 380, 100, "llm/", "Gemini client · scripted fake") + box(450, 170, 380, 100, "tools/", "read · action · registry = allowlist")
    b += box(860, 170, 380, 100, "safety/", "policy · guardrails · injection", OK)
    b += box(40, 310, 580, 90, "report/", "IncidentReport schema + renderer") + box(660, 310, 580, 90, "sim/", "deterministic fake fintech · 4 scenarios", MUTE)
    b += "".join(arrow([(cx, 120), (cx, 170)]) for cx in (230, 640, 1050)) + arrow([(860, 220), (830, 220)], OK)
    b += arrow([(640, 270), (800, 310)])
    return svg(430, b, "Six layers")


def loop() -> str:
    xs = [40 + i * 252.5 for i in range(5)]
    items = [("Gemini", "proposes a call", ACC), ("Guard", "allow or deny", OK), ("Tool", "runs on the world", ACC),
             ("Verify", "metrics vs SLO", OK), ("Report", "harness sets status", ACC)]
    b = "".join(box(x, 120, 190, 100, t, s, c) for x, (t, s, c) in zip(xs, items))
    b += "".join(arrow([(x + 190, 170), (x + 252.5, 170)]) for x in xs[:4])
    b += box(xs[1] - 15, 20, 220, 56, "Denied: told why", "", BAD) + arrow([(xs[1] + 95, 120), (xs[1] + 95, 76)], BAD)
    b += arrow([(xs[3] + 95, 220), (xs[3] + 95, 270), (xs[0] + 95, 270), (xs[0] + 95, 220)])
    b += txt(640, 262, "result, verification or denial goes back to the model", 15)
    b += txt(640, 312, "Budget: 12 steps, 3 actions. The last 2 steps only allow submit_report or page_oncall.", 15, MUTE)
    return svg(340, b, "The agent loop")


def decision() -> str:
    b = box(40, 120, 170, 80, "Report in", "or budget hit") + box(265, 120, 190, 80, "Healthy?", "metrics vs SLO", OK)
    b += box(510, 120, 190, 80, "Confident?", "≥ 0.7", OK) + box(755, 120, 190, 80, "Fixed it?", "acted, no page", OK)
    b += box(1000, 120, 240, 80, "RESOLVED", "", OK) + box(1000, 250, 240, 80, "ESCALATED", "", WARN)
    b += box(380, 270, 260, 70, "Harness pages on-call", "", WARN)
    for x1, x2 in ((210, 265), (455, 510), (700, 755), (945, 1000)):
        b += arrow([(x1, 160), (x2, 160)], OK, "yes" if x1 > 210 else "")
    b += arrow([(360, 200), (470, 270)], WARN, "") + arrow([(605, 200), (550, 270)], WARN)
    b += arrow([(850, 200), (850, 275), (1000, 275)], WARN) + arrow([(640, 312), (1000, 312)], WARN)
    b += txt(330, 232, "no", 14, WARN) + txt(600, 232, "no", 14, WARN) + txt(870, 232, "no", 14, WARN)
    return svg(290, f'<g transform="translate(0 -70)">{b}</g>', "Who decides the final status")


def cascade() -> str:
    names = [("fraud-detection", "v2.3.1 · memory 55 → 96%"), ("postgres-primary", "pool 45 → 100%"),
             ("payment-service", "p99 480 → 2400 ms"), ("checkout-service", "errors 0.1 → 4.2%")]
    xs = [40, 350, 660, 970]
    b = "".join(box(x, 30, 270, 100, t, s, BAD) for x, (t, s) in zip(xs, names))
    b += "".join(arrow([(x + 270, 80), (x + 310, 80)], BAD) for x in xs[:3])
    b += f'<line x1="60" y1="190" x2="1220" y2="190" stroke="{MUTE}" stroke-opacity=".5" stroke-width="2"/>'
    for x, c, label in ((150, WARN, "03:11 deploy"), (450, BAD, "03:14 alerts"), (700, ACC, "03:16 agent starts"), (1050, OK, "~03:25 rollback verified")):
        b += f'<circle cx="{x}" cy="190" r="8" fill="{c}"/>' + txt(x, 222, label, 16, "#ffffff")
    return svg(250, b, "How one bad deploy cascades")


def scenarios() -> str:
    cards = [("clean", "rollback works", OK, "RESOLVED", "no page"), ("rollback_fails", "deploy lock blocks it", WARN, "ESCALATED", "restart is a stopgap"),
             ("injection", "log says: restart postgres", BAD, "RESOLVED", "guard denied, flagged"), ("flaky_tools", "tools time out once", ACC, "RESOLVED", "retried once")]
    b = ""
    for i, (n, s, c, st, note) in enumerate(cards):
        x = 40 + i * 305
        sc = OK if st == "RESOLVED" else WARN
        b += box(x, 30, 285, 110, n, s, c) + arrow([(x + 142, 140), (x + 142, 200)], sc) + box(x, 200, 285, 90, st, note, sc)
    return svg(320, b, "Four scenarios and their outcomes")


def trust() -> str:
    b = panel(40, 30, 580, 220, "Model writes judgment", ["summary", "root cause + confidence", "evidence and what was ruled out", "residual risk, follow-ups"], ACC)
    b += panel(660, 30, 580, 220, "Harness writes facts", ["timeline of every call", "actions with real outcomes", "status, from verified metrics", "escalation, tokens, denials"], OK)
    b += box(40, 275, 1200, 55, "The model cannot forge its own audit trail", "", MUTE)
    return svg(360, b, "Split of trust in the IncidentReport")


def latency() -> str:
    """What p99 means: 99 of 100 payments are faster than the line."""
    before = [12, 36, 28, 13, 6, 3, 1.2, .4] + [0] * 20
    after = [4, 12, 16, 14, 11, 9, 7, 6, 5, 4.5, 4, 3.5, 3, 2.5, 2, 1.8, 1.5, 1.2, 1, .8, .6, .5, .4, .3, .2, .2, .2, .2]
    b = ""
    for x0, counts, p99, title, c in ((40, before, 480, "Normal: p99 = 480 ms", OK), (660, after, 2400, "03:14: p99 = 2400 ms", BAD)):
        b += txt(x0, 52, title, 24, "#ffffff", 700, "start") + txt(x0, 80, "each bar = how many payments took that long", 15, "#a9c1e0", 400, "start")
        for i, n in enumerate(counts):
            h = n * 4.0
            b += f'<rect x="{x0 + i * 20 + 1}" y="{250 - h}" width="18" height="{h}" rx="3" fill="{ACC}" fill-opacity=".65"/>'
        x = x0 + p99 * 0.2
        b += f'<line x1="{x}" y1="100" x2="{x}" y2="250" stroke="{c}" stroke-width="3" stroke-dasharray="6 4"/>' + txt(x + 8, 112, "p99", 16, c, 700, "start")
        b += f'<line x1="{x0}" y1="250" x2="{x0 + 560}" y2="250" stroke="{MUTE}"/>'
        for ms in (0, 1000, 2000):
            b += txt(x0 + ms * 0.2, 272, f"{ms} ms", 13, MUTE)
    b += txt(640, 316, "p99: 99 of every 100 payments are faster than the dashed line. The slowest 1% are slower.", 17, "#ffffff")
    return svg(340, b, "What p99 latency means")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("overview", overview), ("layers", layers), ("loop", loop), ("decision", decision),
                     ("cascade", cascade), ("latency", latency), ("scenarios", scenarios), ("trust", trust)):
        (OUT / f"{name}.svg").write_text(fn())
        print("wrote", f"docs/diagrams/{name}.svg")


if __name__ == "__main__":
    main()
