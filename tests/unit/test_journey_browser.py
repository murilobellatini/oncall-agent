"""Layout of the report: sticky legend and one column width (AC-JL1, AC-JL2). The browser part runs in the CI job `journey`."""

import os
import re
from collections.abc import Iterator

import pytest

from incident_agent.journey import cases
from incident_agent.journey.build import build_case
from incident_agent.journey.shared import asset


def test_css_has_the_sticky_legend_and_no_block_width():
    """AC-JL1, JL2 (plain check, runs everywhere): the legend is sticky at the top; no block sets its own width."""
    css = asset("report.css")
    assert re.search(r"details\.all>\.lg\{position:sticky;top:0", css)
    for block in (r"\.tk2", r"\.sec2", r"\.card2", r"details\.all"):
        for rule in re.findall(block + r"\{([^}]*)\}", css):
            assert "max-width" not in rule and not re.search(r"(^|;)width:", rule), (block, rule)
    assert re.search(r"\.wrap\{max-width:\d+px;box-sizing:border-box;width:100%;margin:0 auto", css)


@pytest.fixture(scope="module")
def page() -> Iterator[object]:
    """The report of the escalated case open in Chromium; the tests skip when none is installed."""
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--no-sandbox"])
        except Exception as exc:  # no browser installed
            pytest.skip(f"no Chromium available: {exc}")
        pg = b.new_page(viewport={"width": 900, "height": 700})
        pg.set_content(build_case(cases.run_scripted("rollback_fails")).files["report.html"])
        yield pg
        b.close()


def test_legend_stays_visible_while_the_steps_scroll(page) -> None:
    """AC-JL1: open the steps, scroll to the last one: the legend is still at the top of the viewport."""
    page.click("details.all > summary")
    page.evaluate("document.querySelector('ol.rl li:last-child').scrollIntoView()")
    page.wait_for_timeout(200)
    top = page.evaluate("document.querySelector('details.all > .lg').getBoundingClientRect().top")
    assert -1 <= top <= 1 and page.is_visible("details.all > .lg")


def test_all_blocks_share_one_column(page) -> None:
    """AC-JL2: the top card, the sections and the steps block have the same left and right edge."""
    edges = page.evaluate(
        "[...document.querySelectorAll('.tk2, .sec2 > .card2, .sec2 > ol, details.all')]"
        ".map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })"
    )
    assert len(edges) >= 4 and len({tuple(e) for e in edges}) == 1, edges
