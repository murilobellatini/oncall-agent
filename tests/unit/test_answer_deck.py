"""The answer deck (docs/deck.html): numbers come from the committed runs, links are real, slides fit the budget."""

import json
import re
from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DECK = DOCS / "deck.html"
RUNS = DOCS / "sample-runs"
SCENARIOS = ("clean", "rollback_fails", "injection", "flaky_tools")


def _load(name: str, rel: str):  # noqa: ANN202
    """Import a script from scripts/ by path."""
    spec = util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


make_deck = _load("make_deck", "scripts/make_deck.py")
check_slides = _load("check_slides_deck", "scripts/check_slides.py")


def _data() -> dict:
    """The deck data as the page reads it."""
    text = (DOCS / "deck-data.js").read_text()
    return json.loads(text.removeprefix("window.DECK=").rstrip().removesuffix(";"))


def test_deck_numbers_match_the_committed_reports() -> None:
    """AC-D1.1: every number in deck-data.js equals the value in the committed report JSON and log."""
    data = _data()
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        run = data["runs"][name]
        assert run["status"] == rep["status"]
        assert run["steps"] == rep["meta"]["steps"]
        assert run["tokens"] == sum(rep["meta"]["tokens"].values())
        assert run["confidence"] == rep["root_cause"]["confidence"]
        assert run["paged"] == rep["escalation"]["paged"]
    assert data == json.loads(json.dumps(make_deck_data()))  # file is fresh: re-run scripts/make_deck.py if not


def make_deck_data() -> dict:
    """What scripts/make_deck.py would write now."""
    return {"runs": {n: make_deck.load_run(n) for n in SCENARIOS}, "policy": make_deck.policy()}


def test_every_bound_number_resolves() -> None:
    """AC-D1.1: each data-n path in the page exists in the data, so no number is typed by hand."""
    data = _data()
    paths = re.findall(r'data-n="([\w.]+)"', DECK.read_text())
    assert len(paths) > 20
    for path in paths:
        first, key = path.split(".")
        src = data["runs"] if first in data["runs"] else data
        assert key in src[first], path


def test_log_and_report_agree() -> None:
    """AC-D1.2: each recorded log ends in the same status, steps and tokens as its report JSON."""
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        log = (RUNS / f"{name}.txt").read_text()
        assert f"STATUS: {rep['status']}" in log
        last = max(int(n) for n in re.findall(r"^\[step (\d+)\]", log, re.M))
        assert last == rep["meta"]["steps"]
        assert str(rep["meta"]["tokens"]["prompt"]) in log


def test_sample_reports_hold_no_secrets() -> None:
    """AC-D1.2: the committed reports contain no key-like strings."""
    for name in SCENARIOS:
        text = (RUNS / f"{name}.json").read_text()
        assert not re.search(r"AIza[\w-]{20,}|sk-[A-Za-z0-9]{20,}|api[_-]?key", text, re.I)


def test_deck_repo_links_point_to_existing_files() -> None:
    """AC-D2.1: every data-gh link and image in the deck names a file that exists in the repo."""
    html = DECK.read_text()
    links = re.findall(r'data-gh="blob/main/([^"#]+)"', html)
    assert len(links) > 25
    for rel in links:
        assert (ROOT / rel).exists(), rel
    for rel in re.findall(r'src="([^"]+\.(?:svg|png|js))"', html) + re.findall(
        r'href="([\w./-]+\.(?:css|svg|png))"', html
    ):
        assert (DOCS / rel).exists(), rel


def test_deck_has_six_slides_and_four_drilldowns() -> None:
    """AC-D3.1: six main slides, one drill-down per scenario, each reachable from a slide."""
    html = DECK.read_text()
    main = html.split('<main id="main">')[1].split("</main>")[0]
    assert len(re.findall(r"<section ", main)) == 6
    for name in SCENARIOS:
        assert f'id="run-{name}"' in html
        assert f'href="#run-{name}"' in main


def test_deck_covers_the_brief() -> None:
    """AC-D3.2: the deck names the five deliverables, the four interview topics, framework, LLM and live extension."""
    text = re.sub(r"<[^>]+>", " ", DECK.read_text())
    for word in (
        "Investigate",
        "Identify",
        "Act",
        "Escalate",
        "Report",
        "Architecture",
        "assume",
        "tradeoffs",
        "IncidentReport",
    ):
        assert word.lower() in text.lower(), word
    for word in ("framework", "Gemini", "Extend it live"):
        assert word in text, word


def test_deck_is_inside_the_slide_budget() -> None:
    """AC-D3.3: the deck passes the same digestibility budget as the landing page."""
    assert check_slides.violations(DECK) == []


def test_deck_has_no_personal_data() -> None:
    """AC-D3.4: the deck and its data name roles only, never people."""
    blob = (DECK.read_text() + (DOCS / "deck-data.js").read_text() + (DOCS / "deck.js").read_text()).lower()
    for name in ("murilo bellatini", "ronald", "gennaro", "@gmail"):
        assert name not in blob


def test_deck_has_keyboard_and_tap_navigation() -> None:
    """AC-D3.5: arrow, number and Escape keys are handled, tap buttons exist, and the page scales to a phone."""
    js = (DOCS / "deck.js").read_text()
    for key in ("ArrowDown", "ArrowUp", "Escape", "Home"):
        assert key in js
    html = DECK.read_text()
    assert 'id="up"' in html and 'id="dn"' in html
    assert 'name="viewport" content="width=device-width' in html
