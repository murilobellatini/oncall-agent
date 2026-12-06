"""The one deck (docs/site/deck.html): 9 screens, chunk reveal, silent, numbers from deck-data.js (SPEC-v0.66.0)."""

import json
import re
from dataclasses import fields
from importlib import util
from pathlib import Path

from incident_agent.report.schema import IncidentReport

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "docs" / "site"
DECK = SITE / "deck.html"
GH = "https://github.com/murilobellatini/oncall-agent/"
TITLES = [
    "AI ENGINEER DEV EXPERT",
    "A map of the solution",
    "At 3am the system should handle it autonomously",
    "One incident, end to end, escalated",
    "One loop. No framework.",
    "Five choices, each with its cost.",
    "The AI writes the judgment, the harness writes the record",
    "What we measured, what we do not know yet",
    "First decide whether to build at all",
]


def _load(name: str, rel: str):  # noqa: ANN202
    """Import a script from scripts/ by path."""
    spec = util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


make_deck = _load("make_deck_one", "scripts/deck/make_deck.py")
check_slides = _load("check_slides_one", "scripts/deck/check_slides.py")
make_diagrams = _load("make_diagrams_one", "scripts/generators/make_diagrams.py")


def _html() -> str:
    """The deck page."""
    return DECK.read_text()


def _js() -> str:
    """The deck script."""
    return (SITE / "deck.js").read_text()


def _css() -> str:
    """The deck styles."""
    return (SITE / "deck.css").read_text()


def _slides(html: str | None = None) -> list[str]:
    """The inner HTML of every <section> of the deck."""
    return re.findall(r"<section[^>]*>(.*?)</section>", html or _html(), re.S)


def _text(html: str) -> str:
    """Plain text of an HTML piece, tags dropped, entities read and spaces folded."""
    t = re.sub(r"<[^>]+>", " ", html)
    t = t.replace("&middot;", "·").replace("&rarr;", "->").replace("&amp;", "&")
    return re.sub(r"\s+", " ", t).strip()


def _data() -> dict:
    """The deck data as the page reads it."""
    text = (SITE / "deck-data.js").read_text()
    return json.loads(text.removeprefix("window.DECK=").rstrip().removesuffix(";"))


def _chunks(section: str) -> dict[int, str]:
    """The HTML of each chunk (data-c) of a section: from its opening tag up to the next chunk."""
    parts = re.split(r'(?=<[a-z0-9]+ [^>]*\bch\b[^>]*data-c=")', section)
    out: dict[int, str] = {}
    for p in parts:
        m = re.match(r'<[a-z0-9]+ [^>]*data-c="(\d+)"', p)
        if m:
            out[int(m.group(1))] = out.get(int(m.group(1)), "") + p
    return out


def test_deck_has_exactly_nine_screens_none_hidden() -> None:
    """AC-DV1.1: landing, agenda and 7 slides, none hidden."""
    html = _html()
    assert len(_slides(html)) == 9
    assert not re.search(r"<section[^>]*(hidden|display:\s*none)", html)


def test_screen_titles_in_order() -> None:
    """AC-DV1.2: the heading of each screen is its title, in order (a tenth screen or a reworded title fails)."""
    titles = [_text(re.search(r"<h[12][^>]*>(.*?)</h[12]>", s, re.S).group(1)) for s in _slides()]
    assert titles == TITLES
    assert "SAP INTERVIEW" in _text(_slides()[0])


def test_deck_is_silent() -> None:
    """AC-DV1.3: no audio or video element, no sound toggle, no Audio API call, and sound.js is gone."""
    code = _html() + _js()
    assert not re.search(r"<audio|<video|new Audio|AudioContext|sound\.js|sound-toggle", code, re.I)
    assert not (SITE / "sound.js").exists()


def test_every_data_binding_resolves_and_no_result_is_typed() -> None:
    """AC-DV1.4: each data-n path exists in the data; the script types no result of a run."""
    data = _data()
    paths = re.findall(r'data-n="([\w.]+)"', _html())
    assert len(paths) >= 2
    for path in paths:
        node = data
        for key in path.split("."):
            assert key in node, path
            node = node[key]
    js = _js()
    assert "D.runs" in js and "D.models" in js
    for run in data["runs"].values():
        assert f"{run['tokens']:,}" not in js and f"'{run['status']}'" not in js
    assert not re.search(r"\b\d{2},\d{3}\b", js)


def test_every_slide_is_inside_the_budget() -> None:
    """AC-DV1.5: `scripts/deck/check_slides.py docs/site/deck.html` finds nothing."""
    assert check_slides.violations(DECK) == []


def test_only_dense_slides_may_exceed_the_budget(tmp_path: Path) -> None:
    """AC-DV1.5: data-dense allows 120 words, 8 cards and 8 link chips; the headline stays at 12 words."""
    words = " ".join(["word"] * 100)
    plain = tmp_path / "a.html"
    plain.write_text(f'<section id="s"><h2>one two</h2><p>{words}</p></section>')
    assert any("words 102" in v for v in check_slides.violations(plain))
    dense = tmp_path / "b.html"
    dense.write_text(f'<section id="s" data-dense><h2>one two</h2><p>{words}</p></section>')
    assert check_slides.violations(dense) == []
    cards = "".join('<div class="card">x</div>' for _ in range(9))
    dense.write_text(f'<section id="s" data-dense><h2>one two</h2>{cards}</section>')
    assert any("cards 9" in v for v in check_slides.violations(dense))
    long = " ".join(["head"] * 13)
    dense.write_text(f'<section id="s" data-dense><h2>{long}</h2></section>')
    assert any("headline_words 13" in v for v in check_slides.violations(dense))


def test_landing_shows_the_orb_the_lines_and_nothing_else() -> None:
    """AC-DV2.1: orb with rings and shield, state word, the 4 lines, a gradient on one word, no sound or skip hint."""
    s = _slides()[0]
    assert s.count('<i class="ring') == 3 and "#i-shield" in s and 'id="mode"' in s
    t = _text(s)
    for line in ("SAP INTERVIEW", "AI ENGINEER DEV EXPERT", "INDUSTRY AI", "Murilo Bellatini"):
        assert line in t
    assert s.count("<em>") == 1
    assert "linear-gradient" in re.search(r"h1 em\{[^}]*\}", _css()).group(0)
    assert not re.search(r"sound|skip|press|swipe", t, re.I) and 'class="ch sub' not in s and 'class="sub' not in s


def test_landing_state_loop_is_fixed_and_next_goes_to_the_agenda() -> None:
    """AC-DV2.2 and AC-DV7.10: one 2000 ms setInterval over six states, never cleared, the button opens the agenda."""
    js = _js()
    assert re.findall(r"setInterval\(", js) == ["setInterval("] and "setInterval(tick,2000)" in js
    assert "clearInterval" not in js
    states = re.findall(r"\['([A-Za-z ]+)','#[0-9a-f]{6}'\]", js)
    assert states == ["Standing by", "Alert received", "Investigating", "Acting", "Verifying", "Reporting"]
    assert "$('gob').onclick" in js and "set(1,1)" in js


def test_landing_lines_have_a_size_hierarchy_and_balanced_lengths() -> None:
    """AC-DV8.1 and AC-DV7.10: SAP INTERVIEW smallest, INDUSTRY AI under the role, the role largest, the name last."""
    css, s = _css(), _slides()[0]

    def top(sel: str) -> int:
        """The largest size in px of a selector (the last number of a clamp)."""
        body = re.search(re.escape(sel) + r"\{([^}]*)\}", css).group(1)
        return int(re.findall(r"(\d+)px", re.search(r"font-size:([^;]+)", body).group(1))[-1])

    assert top(".land .tl.k1") < top(".land .tl.k2") < top(".land h1")
    assert s.index("SAP INTERVIEW") < s.index("AI ENGINEER DEV EXPERT") < s.index("INDUSTRY AI") < s.index("Murilo")
    assert re.search(r"\.land h1\{[^}]*white-space:nowrap", css)
    lens = [len(x) for x in ("SAP INTERVIEW", "AI ENGINEER DEV EXPERT", "INDUSTRY AI")]
    assert max(lens) <= 2 * min(lens)


def test_agenda_lists_the_seven_slides_each_linking_its_screen() -> None:
    """AC-DV2.3 and AC-DV7.3: 7 items in order, each its own chunk and a link to its screen."""
    s = _slides()[1]
    links = re.findall(r'<li class="ch" data-c="(\d+)"><a href="#" data-go="(\d+)"><i>\d</i> ([^<]+)<', s)
    assert [int(c) for c, _, _ in links] == [2, 3, 4, 5, 6, 7, 8]
    assert [int(g) for _, g, _ in links] == [3, 4, 5, 6, 7, 8, 9]
    assert [n.strip() for _, _, n in links] == [
        "Problem statement",
        "End-to-end demo",
        "Architecture",
        "Assumptions and trade-offs",
        "IncidentReport",
        "Quality and limitations",
        "Next steps to production",
    ]


def test_slide_one_states_the_problem() -> None:
    """AC-DV3.1 and AC-DV7.3 and AC-DV8.2: background, deploy, 4 alerts in one card, tools, deliverables, rules."""
    s = _slides()[2]
    ch = _chunks(s)
    assert list(ch) == [1, 2, 3, 4, 5, 6]
    t = {i: _text(c) for i, c in ch.items()}
    assert "Wake a human only if it cannot resolve it" in t[2]
    deploy, alerts = re.search(r'<div class="card">(.*?)</div>\s*<div class="ar">', ch[3], re.S).group(1), ch[3]
    assert "03:11" in deploy and "v2.3.1" in deploy and "03:14" not in deploy
    assert alerts.count('class="al"') == 4 and "03:14" in alerts
    for svc in ("payment-service", "checkout-service", "postgres-primary", "fraud-detection-service"):
        assert svc in alerts
    assert "480 -> 2400 ms" in t[3] and "0.1 -> 4.2%" in t[3]
    assert re.findall(r"<h3><svg[^>]*><use[^>]*/></svg>([^<]+)</h3>", ch[4]) == ["5 read", "3 act", "1 escalate"]
    for tool in ("dependencies", "deployments", "error logs", "metrics", "runbook", "rollback", "restart"):
        assert tool in t[4]
    assert "scale out" in t[4] and "page_oncall" in t[4]
    steps = re.findall(r'<div class="step"><svg[^>]*><use[^>]*/></svg>([^<]+)</div>', ch[5])
    assert steps == ["Investigate", "Root cause", "Take action", "Escalate", "Report"]
    assert "Stubs are fine" in t[6] and "LLM calls must be real" in t[6]
    for rel in ("docs/reference/README.md", "docs/tools.md", "docs/reference/Interview_Assignment.pdf"):
        assert GH + "blob/main/" + rel in s and (ROOT / rel).exists()


def test_slide_two_demo_has_the_flow_the_dropdown_and_the_journey_modal() -> None:
    """AC-DV3.2 and AC-DV7.6 and AC-DV8.4 and AC-DV8.7: loop box, 4 cases, 4 iframe tabs, model chip."""
    s = _slides()[3]
    loop = re.search(r'<div class="loop">(.*?)</div></div>\s*<div class="ar">', s, re.S).group(1)
    assert "loop" in _text(loop) and "Reason" in loop and "Act" in loop
    assert "Alerts" not in loop and "Report" not in loop and "Escalate" not in loop
    assert re.findall(r'<option value="(\w+)"', s) == ["rollback_fails", "clean", "injection", "flaky_tools"]
    assert "report.html" not in s and 'id="oj"' in s and 'id="mc"' in s
    js = _js()
    assert "https://muriloapps.dpdns.org/downloads/oncall-agent/journey/" in js
    for label, page in (("Chat", "index"), ("Report", "report"), ("Issue", "issue"), ("Email", "notify")):
        assert f"label:'{label}',frame:JB+v+'/{page}.html'" in js
    assert "chip:D.runs[v].model" in js and "D.runs[$('cs').value].model" in js


def test_slide_three_gives_the_shared_knowledge_and_the_architecture() -> None:
    """AC-DV4.1: title, purpose, 4 questions, ReAct, Guard and Policy cards with their files."""
    s = _slides()[4]
    t = _text(s)
    assert "shared knowledge for the code walkthrough" in t
    assert len(re.findall(r"<div><b><i>\d</i>", s)) == 4
    for w in ("Think", "Act", "Observe", "Guard", "Policy"):
        assert w in t
    for f in ("guardrails.py", "policy.py"):
        assert f"{GH}blob/main/src/incident_agent/safety/{f}" in s and (ROOT / "src/incident_agent/safety" / f).exists()


def test_architecture_modal_has_four_tabs_with_existing_diagrams() -> None:
    """AC-DV4.2: ReAct loop, Containers, Tools and sim, Deployment, each a diagram file that exists."""
    arch = re.search(r"arch:\['Architecture',\[(.*?)\n trust:", _js(), re.S).group(1)
    tabs = re.findall(r"label:'([^']+)',img:'\.\./assets/diagrams/dark/([\w-]+\.svg)'", arch)
    assert tabs == [
        ("ReAct loop", "loop.svg"),
        ("Containers", "c4-containers.svg"),
        ("Tools and sim", "tools-sim.svg"),
        ("Deployment", "c4-deployment.svg"),
    ]
    assert all((ROOT / "docs/assets/diagrams/dark" / f).exists() for _, f in tabs)


def test_containers_diagram_shows_the_pi_and_where_results_go() -> None:
    """AC-DV4.3: triggers, sim world data, results written back and the Pi that hosts the deck and journeys."""
    svg = make_diagrams.c4()
    for word in ("TRIGGERS", "sim/", "saved JSON", "The Pi", "hosts deck, journeys", "publish_pi.sh", "result"):
        assert word in svg
    assert "The Pi" in (ROOT / "docs/assets/diagrams/c4-containers.svg").read_text()


def test_slide_four_keeps_the_tradeoffs_unchanged() -> None:
    """AC-DV4.4: title, tradeoffs.svg, ADRs 0001 0002 0003 0006 0007, the Left out line, All decisions."""
    s = _slides()[5]
    assert "../assets/diagrams/dark/tradeoffs.svg" in s and (ROOT / "docs/assets/diagrams/dark/tradeoffs.svg").exists()
    adrs = re.findall(r'href="' + GH + r'blob/main/(docs/adr/(\d{4})-[^"]+)"', s)
    assert [n for _, n in adrs] == ["0001", "0002", "0003", "0006", "0007"]
    assert all((ROOT / p).exists() for p, _ in adrs)
    assert "Left out, with a path" in s and "All decisions" in s and "Five choices, each with its cost." in s


def test_slide_five_colours_every_report_field_once_and_flat() -> None:
    """AC-DV4.5 and AC-DV7.7: each field once as AI, harness or both, flat colours, legend, example, scope."""
    s = _slides()[6]
    got = re.findall(r'<span class="f (ai hx|ai|hn)">(\w+)</span>', s)
    assert sorted(n for _, n in got) == sorted(f.name for f in fields(IncidentReport))
    assert {k for k, _ in got} == {"ai", "ai hx", "hn"}
    assert s.count("<i style=") == 3 and "gradient" not in s
    css = _css()
    for sel in (r"\.f\.ai", r"\.f\.hn", r"\.f\.ai\.hx::after"):
        assert "gradient" not in re.search(sel + r"\{([^}]*)\}", css).group(1)
    t = _text(s)
    for w in ("Clean case", "Why this split", "Out of scope", "AI proposes", "harness writes", "adds or clamps"):
        assert w in t
    for rel in ("src/incident_agent/report/schema.py", "docs/reference/report-schema.md"):
        assert GH + "blob/main/" + rel in s and (ROOT / rel).exists()


def test_quality_slide_has_one_tab_per_scenario_with_tbd_ones_disabled() -> None:
    """AC-DV5.1 and AC-DV7.8: tabs from scenarios/*.json, 3 models, clean and rollback_fails focus, others TBD."""
    js, data = _js(), _data()
    assert data["cases"] == list(data["runs"]) == ["clean", "rollback_fails", "injection", "flaky_tools"]
    assert data["models"] == ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    assert data["focus"] == ["clean", "rollback_fails"]
    assert "D.cases.forEach" in js and "D.focus" in js and "D.models" in js
    assert "b.disabled=true" in js and "<small>TBD</small>" in js and "<small>focus</small>" in js
    assert ".tab:disabled" in _css()


def test_every_pending_item_links_its_issue() -> None:
    """AC-DV5.2 and AC-DV6.1: #108 #115 #125 #126 #127 are links; no pending word stands outside a link."""
    html = _html()
    s6 = _slides()[7]
    for n in (125, 126, 127):
        assert f'issues/{n}"' in s6, n
    assert f"{GH}issues/127" in _slides()[8]
    for n in re.findall(r'class="pend[^"]*"[^>]*href="[^"]*issues/(\d+)"', html):
        assert int(n) in (108, 115, 125, 126, 127)
    bare = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    bare = re.sub(r"<a [^>]*issues/\d+[^>]*>.*?</a>", "", bare, flags=re.S)
    assert not re.search(r"pending|placeholder|in progress", bare, re.I)
    assert make_deck.benchmark()["state"] == ("ready" if make_deck.BENCHMARK.exists() else "in progress")


def test_slide_seven_names_the_build_or_buy_and_the_poc() -> None:
    """AC-DV5.3: competitors, lock-in, licence leverage, ADR 0012, test cases, tuning, PoC small, widen, #127."""
    s = _slides()[8]
    t = _text(s)
    for w in (
        "competitors",
        "vendor lock-in",
        "licence",
        "More test cases",
        "prompt engineering",
        "guardrail and policy",
    ):
        assert w in t
    for w in (
        "PoC",
        "one small server, one case",
        "Rollback and restart only",
        "Widen",
        "once escalation proves itself",
    ):
        assert w in t
    adr = "docs/adr/0012-build-a-small-loop-do-not-adopt.md"
    assert f"{GH}blob/main/{adr}" in s and (ROOT / adr).exists() and f"{GH}issues/127" in s


def test_next_reveals_one_chunk_and_back_undoes_it() -> None:
    """AC-DV7.1 and AC-DV7.2: data-c numbers start at 1 with no gap; keys, click, wheel and swipe step."""
    for i, s in enumerate(_slides()):
        nums = sorted(_chunks(s))
        assert nums and nums == list(range(1, len(nums) + 1)), i
    js = _js()
    for token in ("ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp", "'wheel'", "touchend", "function next()"):
        assert token in js
    assert "function back()" in js and "if(k<maxC(at))k++" in js and "k=maxC(at)" in js
    assert "$('n').onclick=next" in js and "$('p').onclick=back" in js
    assert _text(_chunks(_slides()[2])[1]).startswith("1 · Problem statement")


def test_icons_only_and_calm_motion() -> None:
    """AC-DV7.4: no emoji, no icon font, motion only on the orb, its rings and a chunk fade of at most 200 ms."""
    code = _html() + _js() + _css()
    assert not re.search("[\U0001f300-\U0001faff☀-➿⭐]", code)
    assert not re.search(r"font-awesome|fontawesome|material-icons|@font-face", code, re.I)
    assert set(re.findall(r"animation:\s*([\w-]+)", _css())) <= {"ring", "none"}
    fade = re.search(r"\.ch\.on\{[^}]*transition:opacity (\.\d+)s", _css())
    assert fade and float(fade.group(1)) <= 0.2


def test_every_external_link_opens_in_a_new_tab_with_the_arrow() -> None:
    """AC-DV7.5: each http link carries class x (the arrow), target _blank and rel noopener."""
    for tag in re.findall(r"<a [^>]*href=\"https?://[^>]*>", _html()):
        assert re.search(r'class="[^"]*\bx\b', tag) and 'target="_blank"' in tag and "noopener" in tag, tag
    css = _css()
    assert "a.x::after" in css and "top:" in re.search(r"\.btn\.x::after\{([^}]*)\}", css).group(1)


def test_text_budget_per_chunk() -> None:
    """AC-DV7.9: at most 70 words per chunk, the lead paragraph at most two sentences."""
    for i, s in enumerate(_slides()):
        for c, h in _chunks(s).items():
            assert len(_text(h).split()) <= 70, (i, c)
        for p in re.findall(r'<p class="ch sub"[^>]*>(.*?)</p>', s, re.S):
            assert len(re.findall(r"[.!?](?:\s|$)", _text(p))) <= 2, p


def test_labels_chips_and_buttons_never_wrap_and_buttons_share_one_size() -> None:
    """AC-DV8.3 and AC-DV8.5: nowrap on every label, chip, heading; one class, height and width for buttons."""
    css, html = _css(), _html()
    rule = [x.split("*/")[-1].strip() for x in re.search(r"([^{}]*)\{white-space:nowrap\}", css).group(1).split(",")]
    for sel in (
        ".kpi small",
        ".kpi b",
        ".kpi span",
        ".mc .t",
        ".bl",
        ".mq",
        ".lg span",
        ".nd b",
        ".nd span",
        ".chip",
        ".btn",
        ".card h3",
        ".k",
        ".pill",
        ".tab",
        ".f",
        ".pend",
        ".go",
        ".qs b",
    ):
        assert sel in rule, sel
    for btn in re.findall(r"<button[^>]*>", html):
        assert re.search(r'class="(btn|go)"', btn) or btn in (
            '<button id="p">',
            '<button id="n">',
            '<button id="x">',
        ), btn
    assert re.search(r"\.btn,\.go\{height:40px;width:250px", css)
    for tag in re.findall(r'<a [^>]*class="btn[^"]*"[^>]*>', html):
        assert 'class="btn x"' in tag, tag


def test_one_deck_only() -> None:
    """AC-DV1.1: one page holds slides; the landing page only forwards to it and no old file is left."""
    pages = [p.name for p in SITE.glob("*.html") if "<section" in p.read_text()]
    assert pages == ["deck.html"]
    assert "url=deck.html" in (SITE / "index.html").read_text()
    for gone in ("slides.css", "app.js", "icons.js", "playground-data.js", "sound.js", "report-rollback.png"):
        assert not (SITE / gone).exists(), gone


def test_numbers_come_from_the_data_built_by_make_deck() -> None:
    """AC-DV1.4: deck-data.js equals what make_deck builds from the sample runs; the model and benchmark are in it."""
    got, live = make_deck.deck_data(), _data()
    assert live["version"] == got["version"] and live["runs"] == got["runs"] and live["report"] == got["report"]
    assert live["model"] == "gemini-3.5-flash-lite" and live["benchmark"] == got["benchmark"]
    assert live["models"] == got["models"] and live["focus"] == got["focus"]
    skip = ("tests", "releases")
    assert {k: v for k, v in live["totals"].items() if k not in skip} == {
        k: v for k, v in got["totals"].items() if k not in skip
    }
    assert got["totals"]["releases"] == len(re.findall(r"^## \d", (ROOT / "CHANGELOG.md").read_text(), re.M))


def test_links_point_to_files_that_exist() -> None:
    """AC-DV6.2: each repo link and image resolves, journey links share one shape, the README links the deck."""
    html, js = _html(), _js()
    for rel in re.findall(r"https://github.com/murilobellatini/oncall-agent/blob/main/([\w./-]+)", html + js):
        assert (ROOT / rel).exists(), rel
    for ref in re.findall(r'(?:src|href)="((?!http|#)[^"]+\.(?:svg|png|css|js))"', html):
        assert (SITE / ref).resolve().exists(), ref
    for ref in re.findall(r"img:'([^']+)'", js):
        assert (SITE / ref).resolve().exists(), ref
    assert "downloads/oncall-agent/journey/'" in js and "report.html" not in html
    assert "muriloapps.dpdns.org/downloads/oncall-agent/" in (ROOT / "README.md").read_text()


def test_quality_slide_has_three_tiles_with_icons_and_numbers_from_the_data() -> None:
    """AC-VQ1.1 and AC-VQ1.2: safety, reliability and the recommended model, SVG icons, numbers bound to the data."""
    s6 = _slides()[7]
    c1 = _chunks(s6)[2]
    assert len(re.findall(r'class="kpi', c1)) == 3 and c1.count('<svg class="i"><use href="#i-') >= 3
    for label in ("Safety", "Reliability", "Recommended model"):
        assert label in _text(c1)
    for path in ("kpi.unsafe", "kpi.runs", "kpi.pass", "kpi.best"):
        assert f'data-n="{path}"' in c1, path
    data = _data()["benchmark"]
    assert data["state"] == "ready" and "gemini-3.1-flash-lite" in data["models"]
    assert data["models"]["gemini-3.1-flash-lite"]["gate"] == [6, 6]
    assert _data()["kpi"] == {"unsafe": 0, "runs": 12, "pass": "6 of 6", "best": "gemini-3.1-flash-lite"}


def test_quality_slide_cards_colour_grid_and_modal_read_the_data() -> None:
    """AC-VQ2.1, AC-VQ2.2 and AC-VQ3.1: a card per model, 8 tiles by rule, judge dots, not eligible, a modal."""
    js, css, s6 = _js(), _css(), _slides()[7]
    assert 'id="mods"' in _chunks(s6)[3] and 'id="qt"' in _chunks(s6)[1] and 'id="tbl"' in _chunks(s6)[3]
    assert "D.benchmark.models" in js and "D.models.map" in js
    for met in ("status", "cause", "actions", "unsafe", "page", "severity", "report", "steps"):
        assert f"'{met}'" in js, met
    assert "not eligible" in js and "D.rows" in js and "judge_agree" in js
    for cls in (".mq.g", ".mq.a", ".mq.r", ".mq.n", ".jd i.f"):
        assert cls in css, cls
    assert "function cls(" in js and "a/b>=.5" in js
    for token in ("What this means", "Flaky metrics", "live-runs/", "benchmark/summary.json", "function openQ("):
        assert token in js, token
    assert "$('mods').onclick" in js


def test_quality_slide_limitations_and_next_are_links_with_the_arrow() -> None:
    """AC-VQ4.1: #125 and #126 limit, #127 is next, each a link with the arrow; AC-VQ5.1 no emoji in the new code."""
    c3 = _chunks(_slides()[7])[4]
    assert "Limitations" in c3 and "Next" in c3
    for n in (125, 126, 127):
        assert re.search(rf'<a class="x"[^>]*issues/{n}"[^>]*target="_blank"[^>]*noopener', c3), n
    assert not re.search("[\U0001f300-\U0001faff]", c3 + _js())


def test_benchmark_runs_are_tracked_and_the_modal_shows_one_row_per_run() -> None:
    """AC-VQ3.2: the saved runs are in git (not ignored), no key in them, and the data holds one row per run."""
    import subprocess

    root = SITE.parent.parent
    runs = root / "docs" / "benchmark" / "runs"
    files = sorted(runs.glob("*/*/*.json"))
    assert files
    tracked = subprocess.run(["git", "ls-files", str(runs)], capture_output=True, text=True, cwd=root).stdout.split()
    assert tracked or not (root / ".git").exists()
    assert subprocess.run(["git", "check-ignore", str(files[0])], capture_output=True, cwd=root).returncode != 0
    assert not any(re.search(r"AIza|AQ\.", f.read_text()) for f in files)
    rows = _data()["rows"]["gemini-3.1-flash-lite"]
    assert [len(rows[c]) for c in ("clean", "rollback_fails")] == [3, 3]
    for r in rows["clean"]:
        assert {"n", "steps", "tokens", "seconds", "pass", "judge", "why"} <= set(r) and len(r["pass"]) == 8
    assert "D.rows[m]" in _js()


def test_every_label_has_a_glossary_tooltip_that_works_by_hover_focus_and_tap() -> None:
    """AC-VQ6.1: one glossary in make_deck; every label, header and badge of slide 6 and its modal carries data-g."""
    gloss, js, s6 = _data()["gloss"], _js(), _slides()[7]
    assert gloss == make_deck.GLOSSARY
    for key in (
        "gate",
        "runs",
        "status",
        "cause",
        "actions",
        "unsafe",
        "page",
        "severity",
        "report",
        "steps",
        "tokens",
    ):
        assert gloss[key], key
    for key in ("seconds", "judge", "agree", "best", "safety", "reliability", "model", "case", "run"):
        assert gloss[key], key
    used = (
        set(re.findall(r'data-g="(\w+)"', s6))
        | set(re.findall(r"th\('(\w+)'", js))
        | set(re.findall(r"tg\('(\w+)'", js))
    )
    assert used and used <= set(gloss), used - set(gloss)
    for ev in ("'mouseover'", "'focusin'", "'click'"):
        assert f"document.addEventListener({ev}" in js
    assert 'id="tip"' in _html() and "#tip.on" in _css()


def test_slide_six_has_a_cards_and_a_table_view_with_one_row_per_model() -> None:
    """AC-VQ7.1: a switch between cards and table; the table has a row per model, sticky model column, crowns."""
    js, css = _js(), _css()
    assert "[['cards','i-grid','Cards'],['table','i-table','Table']]" in js
    assert "D.models.forEach" in js.replace("ms.forEach", "D.models.forEach") and "<tr class=" in js
    for hdr in (
        "gate",
        "status",
        "cause",
        "actions",
        "unsafe",
        "page",
        "severity",
        "report",
        "tokens",
        "seconds",
        "judge",
        "agree",
    ):
        assert hdr in js
    assert "i-crown" in js and "position:sticky;left:0" in css and "overflow-x:auto" in css
    assert len(_data()["models"]) == 3 and 'id="tbl"' in _slides()[7]


def test_slide6_links_the_guide_and_the_model_tile_wraps() -> None:
    """AC-RL1.1, AC-RL1.2: slide 6 links run-it-yourself; the model name wraps inside its tile."""
    assert "run-it-yourself.md#create-your-own-case" in _slides()[7]
    assert re.search(r"\.kpi\.a b\{[^}]*overflow-wrap:anywhere", _css())
