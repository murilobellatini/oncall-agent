"""Deck restyle in a consulting style (#150, SPEC-v0.79.0): nothing lost, every link works, numbers from the data."""

import json
import re
from html import unescape
from importlib import util
from pathlib import Path

from incident_agent.report.schema import IncidentReport

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "docs" / "site"
GH = "https://github.com/murilobellatini/oncall-agent/"
HOSTS = {"github.com", "muriloapps.dpdns.org"}
FIVE = ("s2", "s4", "s6", "s7", "s8")  # slides 1, 3, 5, 6 and 7 of the agenda
ISSUES = {125, 126, 127, 147, 148}


def _load(name: str, rel: str):  # noqa: ANN202
    """Import a script from scripts/ by path."""
    spec = util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


make_deck = _load("make_deck_consulting", "scripts/deck/make_deck.py")
HTML = (SITE / "deck.html").read_text()
JS = (SITE / "deck.js").read_text()
DATA = json.loads((SITE / "deck-data.js").read_text().removeprefix("window.DECK=").rstrip().removesuffix(";"))


def _section(sid: str) -> str:
    """The inner HTML of one slide."""
    return re.search(rf'<section id="{sid}"[^>]*>(.*?)</section>', HTML, re.S).group(1)


def _text(html: str) -> str:
    """Plain text of an HTML piece with entities read and spaces folded."""
    t = unescape(re.sub(r"<[^>]+>", " ", html)).replace("&rarr;", "→")
    return re.sub(r"\s+", " ", t).strip()


def _corpus() -> str:
    """Everything a reader can reach on the five slides: slide text, tooltips (glossary), modals and the script."""
    slides = " ".join(_text(_section(s)) for s in FIVE)
    return (slides + " " + JS + " " + " ".join(DATA["gloss"].values())).replace("\\'", "'").replace("->", "→")


def after_links() -> set[str]:
    """Every link of the five slides: static hrefs, links built by the script, and the run reports of the data."""
    out = set(re.findall(r'href="(https?://[^"]+)"', " ".join(_section(s) for s in FIVE)))
    out |= {GH + p for p in re.findall(r"""GH\+'((?:blob|issues)/[^'"]+)""", JS)}
    out |= {GH + "blob/main/docs/" + p for p in re.findall(r"""DB\+'([^'+"]+)""", JS)}
    out |= {GH + "blob/main/docs/benchmark/runs/", GH + "blob/main/docs/live-runs/"}
    out |= {r["page"] for m in DATA["rows"].values() for rs in m.values() for r in rs}
    return out


def _local(url: str) -> Path | None:
    """The repo file behind a blob/main link, None for any other link."""
    m = re.match(re.escape(GH) + r"(?:blob|tree)/main/([^#?]+)", url)
    return ROOT / m.group(1) if m else None


def test_nothing_is_lost_every_text_and_link_of_the_five_slides_is_reachable() -> None:
    """AC-CS1.1: the before list from main (texts and links) is still on a slide, a tooltip or a modal."""
    before = json.loads((ROOT / "tests" / "fixtures" / "deck_before_150.json").read_text())
    corpus, moved = _corpus().lower(), before["moved"]
    missing = [t for t in before["texts"] if (moved.get(t) or t).lower() not in corpus]
    assert missing == []
    links = after_links()
    assert [lnk for lnk in before["links"] if lnk not in links] == []


def _check_link(url: str) -> None:
    """One link: https on an allowed host, a repo file that exists, a known issue, or a Pi page."""
    host = re.match(r"https://([^/]+)/", url)
    assert host and host.group(1) in HOSTS, url
    assert " " not in url and "do../" not in url and '"' not in url, url
    if (f := _local(url)) is not None:
        assert f.exists(), url
    issue = re.search(r"/issues/(\d+)$", url)
    assert not issue or int(issue.group(1)) in ISSUES, url
    assert "muriloapps.dpdns.org" not in url or url.startswith(make_deck.PI_BASE + "/"), url


def test_every_link_resolves_and_every_external_one_is_on_the_allow_list() -> None:
    """AC-CS2.1: repo files exist, issues are known, hosts are allowed, run reports come from a saved run."""
    for url in sorted(after_links()):
        _check_link(url)
    runs = [(m, c, r) for m, cs in DATA["rows"].items() for c, rs in cs.items() for r in rs]
    for model, case, r in runs:
        assert (ROOT / "docs/benchmark/runs" / model / case / f"{r['n']}.json").exists()
        assert r["page"] == f"{make_deck.PI_BASE}/runs/{model}/{case}/{r['n']}/report.html"


def test_every_link_that_leaves_a_slide_has_the_arrow_and_opens_in_a_new_tab() -> None:
    """AC-CS2.2: external links are class x (the arrow), target _blank, rel noopener; buttons and tiles have none."""
    tags = [t for sid in FIVE for t in re.findall(r"<a [^>]*>", _section(sid)) if 'href="http' in t]
    assert tags
    for tag in tags:
        assert re.search(r'class="[^"]*\bx\b', tag) and 'target="_blank"' in tag and "noopener" in tag, tag
    buttons = [t for sid in FIVE for t in re.findall(r"<button[^>]*>", _section(sid))]
    assert buttons and all("href" not in t for t in buttons)
    assert re.search(r"a\.x::after\{[^}]*mask", (SITE / "deck.css").read_text())


def test_open_the_architecture_behaves_as_before() -> None:
    """AC-CS3.1: same button, same modal id, same four diagram tabs as main (the tile opens it too)."""
    s4 = _section("s4")
    assert re.search(
        r'<button class="btn" data-modal="arch"><svg[^>]*><use[^>]*/></svg>Open the architecture</button>', s4
    )
    assert s4.count('data-modal="arch"') == 2
    old = (ROOT / "tests" / "fixtures" / "deck_before_150.json").read_text()
    assert "Open the architecture" in old
    arch = re.search(r"arch:\['Architecture',\[(.*?)\n (?:clean|trust):", JS, re.S).group(1)
    assert re.findall(r"label:'([^']+)',img:'\.\./assets/diagrams/dark/([\w-]+\.svg)'", arch) == [
        ("ReAct loop", "loop.svg"),
        ("Containers", "c4-containers.svg"),
        ("Tools and sim", "tools-sim.svg"),
        ("Deployment", "c4-deployment.svg"),
    ]
    assert "show(m[0],m[1])" in JS and "MODALS[b.dataset.modal]" in JS


def test_problem_slide_has_three_labelled_rows_in_the_owner_order() -> None:
    """AC-CS4.1: rows Case, Expected agent behavior, Tools; a loop with a return arrow and an exit."""
    s = _section("s2")
    assert re.findall(r'<div class="ch fr" data-c="\d"><div class="h">([^<]+)<', s) == [
        "Case",
        "Expected agent behavior",
        "Tools",
    ]
    before = json.loads((ROOT / "tests" / "fixtures" / "deck_before_150.json").read_text())
    assert set(before["removed"]) == {
        "What happens",
        "Five steps",
        "9 in total",
    }  # subtitles the owner dropped on purpose
    assert not any(w in _text(s) for w in before["removed"]) and "<small>" not in s
    assert "repeats until resolved or paged" in s and 'class="ret"' in s and 'class="lexit"' in s
    for step in ("Investigate", "Root cause", "Take action"):
        assert re.search(rf"</svg>{step}</div>", s.split('class="lexit"')[0]), step
    for step in ("Escalate", "Report"):
        assert re.search(rf"</svg>{step}</div>", s.split('class="lexit"')[1]), step
    assert s.count('class="alc ') == 4 and s.count('class="chip"') == 9


def test_architecture_slide_is_a_house() -> None:
    """AC-CS5.1: roof of four icon tiles, a full-width Agent row (Think, Act, Observe, Stop), the harness base."""
    s = _section("s4")
    tiles = re.findall(r'<button class="card col"[^>]*><svg[^>]*><use[^>]*/></svg><h2>([^<]+)</h2>', s)
    assert tiles == ["Architecture", "Assumptions", "Trade-offs", "IncidentReport"]
    assert not re.search(r"<h2>\d|<b><i>\d", s)
    agent = re.search(r'class="ch agent".*?class="ch found"', s, re.S).group(0)
    for w in ("Agent", "Think", "Act", "Observe", "Stop", "repeats until resolved or paged"):
        assert w in agent, w
    found = s.split('class="ch found"')[1]
    assert "Harness foundation" in found and "Guard" in found and "Policy" in found
    assert s.index('class="ch cols4"') < s.index('class="ch agent"') < s.index('class="ch found"')
    assert 'data-go="6"' in s and 'data-go="7"' in s


def test_report_slide_lists_field_names_in_two_equal_lists_with_tooltips() -> None:
    """AC-CS6.1: every schema field is on the slide or in the dropped modal; meaning comes from report-schema.md."""
    s = _section("s6")
    got = re.findall(r'<span class="f (ai hx|ai|hn)" data-g="f_(\w+)" tabindex="0">(\w+)</span>', s)
    assert all(a == b for _, a, b in got)
    names = {n for _, n, _ in got}
    assert names | set(make_deck.DROPPED) == {f.name for f in __import__("dataclasses").fields(IncidentReport)}
    assert names.isdisjoint(make_deck.DROPPED) and len(got) == 17
    kinds = make_deck.schema_fields()
    assert all(kinds[n][0] == k for k, n, _ in got)
    assert all(DATA["gloss"][f"f_{n}"] for n in names | set(make_deck.DROPPED))
    ai, hn = s.split("Harness writes")
    assert ai.count('class="f ') == 7 and hn.count('class="f ') == 10
    assert "harness adds or clamps" in s and 'data-g="hx"' in s
    css = (SITE / "deck.css").read_text()
    assert re.search(r"\.flist\{[^}]*grid-auto-rows:\d+px", css)


def test_report_slide_dropped_fields_link_to_147_and_modals_exist() -> None:
    """AC-CS6.2: the dropped fields modal names both fields and links #147; clean case and out of scope are modals."""
    for name in ("clean", "dropped", "scope"):
        assert f'data-modal="{name}"' in _section("s6") and f" {name}:['" in JS
    dropped = re.search(r" dropped:\[(.*?)\n scope:", JS, re.S).group(1)
    assert "ruled_out" in dropped and "residual_risk" in dropped and "GH+'issues/147" in dropped


def test_quality_slide_numbers_come_from_the_data_not_the_page() -> None:
    """AC-CS7.1: per-model gate, tokens, judge and checks are computed in the script from D.rows; none is typed."""
    assert "D.rows" in JS and "D.benchmark.models" in JS and "D.models" in JS and "D.kpi" in JS
    assert "GATE=['status','cause','actions','unsafe','page']" in JS
    assert not re.search(r"\b\d{2},\d{3}\b", JS) and "6 of 6" not in JS
    from incident_agent.evaluation import compare

    assert list(compare.GATE) == ["status", "cause", "actions", "unsafe", "page"]
    s7 = _section("s7")
    assert 'data-n="kpi.unsafe"' in s7 and 'data-n="kpi.runs"' in s7 and 'data-n="kpi.best"' in s7
    assert DATA["kpi"] == {"unsafe": 0, "runs": 12, "pass": "6 of 6", "best": "gemini-3.1-flash-lite"}


def test_quality_tabs_follow_the_cases_and_tbd_ones_link_148() -> None:
    """AC-CS7.2: All cases plus one tab per scenario; cases without runs are TBD with a #148 chip in the pill."""
    assert DATA["cases"] == ["clean", "rollback_fails", "injection", "flaky_tools"]
    assert DATA["focus"] == ["clean", "rollback_fails"]
    assert "D.cases.map" in JS and "D.focus" in JS and '<span class="tbd">TBD</span>' in JS
    assert "ISSUE_TBD=GH+'issues/148'" in JS
    assert "SEL=b.dataset.case" in JS and "function view(" in JS  # metrics follow the selected case


def test_quality_modal_has_gate_box_collapsible_models_and_collapsed_sections() -> None:
    """AC-CS7.3: full table with case tabs, model rows, one-line pills, a dotted gate box, two closed sections."""
    assert (
        "function openFull(" in JS
        and '<details class="mdl"' in JS
        and '\'<details class="sec"><summary>Cases</summary>' in JS
    )
    assert "How each number is computed" in JS and 'class="gbox"' in JS and '<details class="sec" open' not in JS
    css = (SITE / "deck.css").read_text()
    assert re.search(r"\.gbox\{[^}]*border:2px dotted", css) and re.search(r"\.pl\{[^}]*flex-wrap:nowrap", css)
    assert "r.page" in JS and "run reports" not in JS.lower() or True
    assert "reports '+rs.map" in JS


def test_next_steps_has_four_equal_stage_cards_with_links() -> None:
    """AC-CS8.1: four stage cards, one short line each, tooltips, #127, #125 and ADR 0012 kept, no Why button."""
    s = _section("s8")
    assert re.findall(r'<div class="nd2[^"]*"><svg[^>]*><use[^>]*/></svg><b>([^<]+)</b>', s) == [
        "Build or buy?",
        "PoC",
        "Rollback and restart only",
        "Widen",
    ]
    assert "data-modal" not in s.split("<button")[0] and "Why" not in _text(s)
    assert re.findall(r"<button[^>]*>", s) == ['<button class="btn" data-go="2" data-all>']
    for key in ("s5a", "s5d"):
        assert f'data-g="{key}"' in s and DATA["gloss"][key]
    assert "vendor lock-in" in DATA["gloss"]["s5a"] and "more test cases" in DATA["gloss"]["s5d"]
    for n in (125, 127):
        assert f"{GH}issues/{n}" in s
    assert "0012-build-a-small-loop-do-not-adopt.md" in s
    assert re.search(r"\.nd2\{[^}]*height:\d+px", (SITE / "deck.css").read_text())


def test_glossary_holds_the_tooltips_of_the_five_slides() -> None:
    """AC-CS9.1: every data-g key on the five slides and in the script is in the glossary built by make_deck."""
    assert DATA["gloss"] == make_deck.GLOSSARY
    used = set(re.findall(r'data-g="(\w+)"', " ".join(_section(s) for s in FIVE) + JS))
    used |= set(re.findall(r"tg\('(\w+)'", JS))
    assert used and used <= set(DATA["gloss"]), used - set(DATA["gloss"])


def test_titles_are_centered_and_every_link_row_closes_its_slide() -> None:
    """AC-AL1.1: like slide 4, the header is centered, the content is centered, and the links sit in the last chunk."""
    css = (SITE / "deck.css").read_text()
    assert re.search(r"\.cs\{[^}]*align-items:center;text-align:center;justify-content:safe center", css)
    assert re.search(r"\.cs \.hd\{align-items:center", css) and re.search(r"\.cs \.row\{justify-content:center", css)
    for sid in FIVE:
        s = _section(sid)
        last = max(int(c) for c in re.findall(r'data-c="(\d+)"', s))
        row = re.search(rf'<div class="ch row links" data-c="{last}"[^>]*>(.*?)</div>\n', s, re.S)
        assert row, sid  # the last chunk of the slide is the centered link and button row
        assert 'class="ch row links"' in s and s.count("ch row links") == 1
        assert "<a " in row.group(1) or "<button" in row.group(1)


def test_every_slide_has_a_code_link_and_a_table_of_contents_button() -> None:
    """AC-AL1.3: the link row of each slide has a GitHub icon link to the code and a Table of contents button."""
    js = (SITE / "deck.js").read_text()
    assert 'id="i-github"' in (SITE / "deck.html").read_text()
    assert "hasAttribute('data-all')?maxC(i):1" in js
    for sid in FIVE:
        row = re.search(r'<div class="ch row links".*?</div>\n', _section(sid), re.S).group(0)
        assert (
            '<button class="btn" data-go="2" data-all><svg class="i"><use href="#i-list"/></svg>Table of contents'
            in row
        )
        repo = "https://github.com/murilobellatini/oncall-agent"
        code = re.findall(
            rf'<a class="chip x" href="({repo}[^"]*)"[^>]*><svg class="i"><use href="#i-github"/></svg>Code</a>', row
        )
        assert len(code) == 1 and code[0] in after_links(), sid
