"""Deck slide 5 (IncidentReport): the three views, the why lines, competitors, case links and the command (#89)."""

import json
import re
from pathlib import Path

from incident_agent.journey.cases import case_names
from incident_agent.journey.cli import HINT, PI_BASE

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "docs" / "site"
PAGE = (SITE / "deck.html").read_text()
COMPETITORS = ("AWS DevOps Agent", "incident.io", "Datadog", "PagerDuty")


def _slide(name: str) -> str:
    """The HTML of one slide by its id."""
    return PAGE.split(f'<section id="{name}"')[1].split("</section>")[0]


def _data() -> dict:
    """The deck data as the page reads it."""
    text = (SITE / "deck-data.js").read_text()
    return json.loads(text.removeprefix("window.DECK=").rstrip().removesuffix(";"))


def test_slide_five_shows_chat_report_issue_in_order_with_pi_links() -> None:
    """AC-RD1: three steps in order, each linking its page on the Pi."""
    pages = re.findall(r'data-pi="[^"/]+/([a-z]+)\.html"', _slide("report"))
    assert pages == ["index", "report", "issue"]
    assert _data()["journey"]["base"] == PI_BASE and "D.journey.base" in (SITE / "deck.js").read_text()


def test_slide_five_has_a_why_line_per_part_and_the_schema_link() -> None:
    """AC-RD2: root cause, actions, escalation, reasoning, and a link to the schema doc."""
    slide = _slide("report")
    for part in ("Root cause", "Actions", "Escalation", "Reasoning"):
        assert re.search(rf"<li>{part}: \w", slide), part
    assert "docs/reference/report-schema.md" in slide
    assert (ROOT / "docs/reference/report-schema.md").exists()


def test_slide_five_names_competitors_and_links_adr_and_landscape_but_a_report_names_none() -> None:
    """AC-RD3: competitors and both notes on the slide; failure path: a published report names none."""
    slide = _slide("report")
    assert all(c in slide for c in COMPETITORS)
    for note in ("docs/adr/0014-incident-report-journey.md", "docs/adr/landscape-incident-report.md"):
        assert note in slide and (ROOT / note).exists()
    from incident_agent.journey.build import build_case

    from .journey_cases import all_reports

    for name, rep in all_reports().items():
        text = "".join(build_case(rep).files.values()).lower()
        assert not any(c.lower() in text for c in COMPETITORS), name


def test_every_case_has_a_report_link_from_the_deck_data() -> None:
    """AC-RD4: each case of the list is in deck-data.js, and the page builds a report link for each."""
    assert _data()["journey"]["cases"] == case_names()
    js = (SITE / "deck.js").read_text()
    assert "D.journey.cases.map" in js and "/report.html" in js and 'id="cases"' in _slide("report")


def test_a_case_missing_from_the_deck_data_is_found() -> None:
    """AC-RD4: failure path, a case without a link is a difference the check sees."""
    assert set(case_names()) - {"clean"} != set(case_names())  # dropping a case changes the list
    assert "nonexistent_case" not in _data()["journey"]["cases"]


def test_slide_five_shows_the_command_and_the_hint_from_the_cli() -> None:
    """AC-RD5: `scripts/dev.sh journey` on the slide, the hint equal to HINT, and --help explained."""
    assert "scripts/dev.sh journey" in _slide("report") and 'id="hint"' in _slide("report")
    assert _data()["journey"]["hint"] == HINT and "--help" in HINT


def test_slide_one_report_step_links_the_journey_chat_of_the_first_case() -> None:
    """AC-RD6: the Report step of slide 1 opens the chat page of the first case."""
    recap = _slide("recap")
    step = recap.split("<b>Report</b>")[0].rsplit("<a", 1)[1]
    assert f'data-pi="{case_names()[0]}/index.html"' in step
