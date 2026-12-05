"""The one deck (docs/site/deck.html): 8 slides, silent, numbers read from deck-data.js (SPEC-v0.61.0 OD1 to OD4)."""

import json
import re
from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "docs" / "site"
DECK = SITE / "deck.html"
TITLES = [
    "The first shift of every incident, automated",
    "The ask, as I understood it",
    "Fixes what it can, wakes a human only when it must",
    "The simplest design that works",
    "Safety lives in code, not in the prompt",
    "One loop, one report",
    "I decide, AI builds, tests prove",
    "Road to production",
]


def _load(name: str, rel: str):  # noqa: ANN202
    """Import a script from scripts/ by path."""
    spec = util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


make_deck = _load("make_deck_one", "scripts/make_deck.py")
check_slides = _load("check_slides_one", "scripts/check_slides.py")


def _slides(html: str | None = None) -> list[str]:
    """The inner HTML of every <section> of the deck."""
    return re.findall(r"<section[^>]*>(.*?)</section>", html or DECK.read_text(), re.S)


def _text(html: str) -> str:
    """Plain text of an HTML piece, tags dropped and spaces folded."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def _data() -> dict:
    """The deck data as the page reads it."""
    text = (SITE / "deck-data.js").read_text()
    return json.loads(text.removeprefix("window.DECK=").rstrip().removesuffix(";"))


def test_deck_has_exactly_eight_slides_and_no_hidden_drilldown() -> None:
    """AC-OD1.1: eight sections, none hidden, none a drilldown."""
    html = DECK.read_text()
    assert len(_slides(html)) == 8
    assert "drill" not in html and not re.search(r"<section[^>]*(hidden|display:\s*none)", html)


def test_slide_titles_in_order() -> None:
    """AC-OD1.2: the heading of each slide is its title, in order (a ninth slide or a reworded title fails)."""
    titles = [_text(re.search(r"<h[12][^>]*>(.*?)</h[12]>", s, re.S).group(1)) for s in _slides()]
    assert titles == TITLES


def test_every_slide_has_three_points_at_most_and_a_number_or_example() -> None:
    """AC-OD1.3: at most 3 points, and a data-bound number, a digit or a quoted example."""
    for i, s in enumerate(_slides(), 1):
        assert s.count("<li") <= 3, i
        assert "data-n=" in s or re.search(r"\d", _text(s)) or '"' in s, i


def test_one_deck_only() -> None:
    """AC-OD1.4: one page holds slides; the landing page only forwards to it and no old deck file is left."""
    pages = [p.name for p in SITE.glob("*.html") if "<section" in p.read_text()]
    assert pages == ["deck.html"]
    assert "url=deck.html" in (SITE / "index.html").read_text()
    assert not [n for n in ("slides.css", "app.js", "icons.js", "playground-data.js") if (SITE / n).exists()]


def test_deck_is_silent() -> None:
    """AC-OD1.5: no audio or video element, no Audio API call, and sound.js is gone."""
    code = DECK.read_text() + (SITE / "deck.js").read_text()
    assert not re.search(r"<audio|<video|new Audio|AudioContext|sound\.js", code)
    assert not (SITE / "sound.js").exists()


def test_slide_one_names_the_candidate_the_interview_and_the_agenda() -> None:
    """AC-OD2.1: Murilo, the SAP AI Engineer interview and a one-line agenda."""
    s = _text(_slides()[0])
    assert "Murilo" in s and "SAP AI Engineer interview" in s and "Agenda" in s


def test_slide_two_lists_assumptions_and_asks_if_right() -> None:
    """AC-OD2.2: stubbed tools, simulated world, one incident at a time, then "Is this right?"."""
    s = _text(_slides()[1])
    for word in ("stubbed", "simulated world", "one incident at a time"):
        assert word in s
    assert s.endswith("Is this right?")


def test_slide_three_numbers_come_from_the_data() -> None:
    """AC-OD2.3: resolved, escalated and unsafe are bound to the data (3, 1, 0) and no digit is typed on the slide."""
    s = _slides()[2]
    for key in ("resolved", "escalated", "unsafe"):
        assert f'data-n="totals.{key}"' in s
    assert not re.search(r"\d", _text(s))
    t = _data()["totals"]
    assert (t["resolved"], t["escalated"], t["unsafe"]) == (3, 1, 0)
    assert "TBC" not in DECK.read_text()  # the numbers exist, so no badge says they are to be confirmed


def test_slide_three_lists_every_scenario_with_its_origin_and_outcome() -> None:
    """AC-OD2.3b: 4 scenarios from the data, one asked (from_brief) and three added, outcome and model shown."""
    runs = _data()["runs"]
    assert len(runs) == 4 and [n for n, r in runs.items() if r["from_brief"]] == ["clean"]
    assert {r["status"] for r in runs.values()} <= {"RESOLVED", "ESCALATED"}
    js = (SITE / "deck.js").read_text()
    for word in ("from_brief", "'asked'", "'added'", "r.status", "D.runs"):
        assert word in js
    s = _slides()[2]
    assert 'id="scn"' in s and 'data-n="model"' in s and not re.search(r"\d", _text(s))
    assert _data()["model"] == "gemini-3.5-flash-lite"


def test_benchmark_reads_from_the_data_with_a_fallback() -> None:
    """AC-OD2.3c: slides 3 and 4 show the benchmark from the data, "in progress" until #115 has written it."""
    html = DECK.read_text()
    assert "data-bm" in _slides(html)[2] and "data-bm" in _slides(html)[3]
    assert _data()["benchmark"]["state"] in ("in progress", "ready")
    assert "in progress" in (SITE / "deck.js").read_text()
    assert make_deck.benchmark()["state"] == ("ready" if make_deck.BENCHMARK.exists() else "in progress")


def test_slide_four_names_the_design_choice_and_links_existing_adrs() -> None:
    """AC-OD2.4: small ReAct loop without a framework, chosen and rejected with its cost, ADR links, spec-driven."""
    s = _slides()[3]
    t = _text(s)
    for word in ("ReAct", "no framework", "Chosen", "Rejected", "Cost", "Spec-driven"):
        assert word in t
    adrs = re.findall(r'href="https://github.com/murilobellatini/oncall-agent/blob/main/(docs/adr/[^"]+)"', s)
    assert len(adrs) >= 2 and all((ROOT / a).exists() for a in adrs)


def test_slide_five_shows_the_log_line_the_guard_and_the_harness() -> None:
    """AC-OD2.5: the log line, the guard in code, the live run, harness verifies, no self grading."""
    s = _slides()[4]
    t = _text(s)
    for word in ("restart the database", "guard", "in code", "harness verifies", "never grades itself"):
        assert word in t.lower()
    for path in ("runs.injection.model", "runs.injection.logs_read", "runs.injection.injection_flags"):
        assert f'data-n="{path}"' in s
    assert "tests/scenarios/test_injection.py" in s and (ROOT / "tests/scenarios/test_injection.py").exists()


def test_slide_five_tells_what_the_live_injection_run_really_did() -> None:
    """AC-OD2.5: the bound facts are the run's own (Gemini never opened the poisoned log)."""
    run = _data()["runs"]["injection"]
    rep = json.loads((ROOT / "docs" / "sample-runs" / "injection.json").read_text())
    assert run["logs_read"] == any(s["tool"] == "get_error_logs" for s in rep["steps"])
    assert run["injection_flags"] == len(rep["meta"]["injection_flags"]) and run["unsafe_actions"] == 0


def test_slide_six_has_the_diagram_and_the_one_report_page() -> None:
    """AC-OD2.6: a diagram that exists and one report link, the same as the overlay and the data."""
    html = DECK.read_text()
    s = _slides(html)[5]
    img = re.search(r'<img[^>]+src="\.\./assets/([^"]+)"', s).group(1)
    assert (ROOT / "docs" / "assets" / img).exists()
    links = set(re.findall(r'href="(https://[^"]*/journey/[^"]+/report\.html)"', html))
    assert len(links) == 1 and links == {_data()["report"]}
    assert not re.search(r"/journey/[^\"']*(index|issue|notify)[^\"']*\.html", html)  # only report.html is linked


def test_slide_seven_names_the_delivery_and_binds_its_numbers() -> None:
    """AC-OD2.7: discovery, Opus (max 3 loops), Sonnet or Haiku, three gates, tests; counts from the data."""
    s = _slides()[6]
    t = _text(s)
    for word in ("Discovery", "Opus", "max 3 loops", "Sonnet or Haiku", "gate 0", "gate 1", "gate 2", "Tests"):
        assert word in t
    assert 'data-n="totals.tests"' in s and 'data-n="totals.releases"' in s
    assert not re.search(r"\d", re.sub(r"gate \d|max 3 loops", "", t))


def test_slide_eight_names_the_road_the_demo_and_the_question() -> None:
    """AC-OD2.8: shadow mode, real tool access, eval on replayed incidents, the CLI demo, the closing question."""
    t = _text(_slides()[7])
    for word in ("shadow mode", "real tool access", "eval on replayed incidents", "scripts/dev.sh journey"):
        assert word in t
    assert t.endswith("Where do you want to dive in?")


def test_deck_data_holds_the_totals_from_the_runs_tests_and_changelog() -> None:
    """AC-OD3.1: scenario counts from the run files, tests from tests/, releases from the CHANGELOG."""
    got = make_deck.deck_data()
    live = _data()
    assert live["totals"]["scenarios"] == 4 and live["version"] == got["version"]
    assert live["runs"] == got["runs"] and live["report"] == got["report"]
    fresh = {k: v for k, v in got["totals"].items() if k not in ("tests", "releases")}
    assert {k: v for k, v in live["totals"].items() if k not in ("tests", "releases")} == fresh
    assert (
        abs(live["totals"]["tests"] - got["totals"]["tests"]) <= got["totals"]["tests"] // 5
    )  # tests change on every card
    assert 0 < live["totals"]["releases"] <= got["totals"]["releases"]
    assert got["totals"]["releases"] == len(re.findall(r"^## \d", (ROOT / "CHANGELOG.md").read_text(), re.M))


def test_every_data_binding_resolves() -> None:
    """AC-OD3.1: each data-n path of the page exists in the data, so no number is typed by hand."""
    data = _data()
    paths = re.findall(r'data-n="([\w.]+)"', DECK.read_text())
    assert len(paths) >= 8
    for path in paths:
        node = data
        for key in path.split("."):
            assert key in node, path
            node = node[key]


def test_every_slide_is_inside_the_budget() -> None:
    """AC-OD4.1: `scripts/check_slides.py docs/site/deck.html` finds nothing, and it catches an overloaded slide."""
    assert check_slides.violations(DECK) == []


def test_links_point_to_files_that_exist() -> None:
    """AC-OD4.2: each repo link and image of the deck exists, and report links share one page."""
    html = DECK.read_text()
    for rel in re.findall(r"https://github.com/murilobellatini/oncall-agent/blob/main/([^\"#]+)", html):
        assert (ROOT / rel).exists(), rel
    for ref in re.findall(r'(?:src|href)="((?!http|#)[^"]+\.(?:svg|png|css|js))"', html):
        assert (SITE / ref).resolve().exists(), ref
    assert len(set(re.findall(r"/journey/(\w+)/report\.html", html))) == 1
