"""Browser tests of the answer deck (docs/site/deck.html). Skipped when no Chromium is available (set CHROMIUM_PATH)."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")

PAGE = (Path(__file__).resolve().parents[2] / "docs" / "site" / "deck.html").as_uri()


@pytest.fixture(scope="module")
def browser() -> Iterator[object]:
    """One Chromium for the whole module."""
    with pw.sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--no-sandbox"])
        except Exception as exc:  # no browser installed
            pytest.skip(f"no Chromium available: {exc}")
        yield b
        b.close()


@pytest.fixture(params=[(393, 800), (1366, 768)], ids=["phone", "desktop"])
def page(browser: object, request: pytest.FixtureRequest) -> Iterator[object]:
    """A fresh page at phone and desktop width, collecting console errors."""
    w, h = request.param
    ctx = browser.new_context(viewport={"width": w, "height": h})  # type: ignore[attr-defined]
    pg = ctx.new_page()
    pg.errors = []  # type: ignore[attr-defined]
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))  # type: ignore[attr-defined]
    pg.on("console", lambda m: pg.errors.append(m.text) if m.type == "error" else None)  # type: ignore[attr-defined]
    pg.goto(PAGE)
    yield pg
    ctx.close()


def test_deck_loads_and_fills_numbers(page) -> None:
    """AC-D1.1: no console errors, and every bound number is filled from the data."""
    page.wait_for_timeout(300)
    assert page.errors == []
    filled = (
        "[...document.querySelectorAll('[data-n]')].every(e => e.textContent.trim() && e.textContent !== 'undefined')"
    )
    assert page.evaluate(filled)


def test_no_horizontal_scroll(page) -> None:
    """AC-D3.5: the deck does not scroll sideways, on a phone or a laptop."""
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def test_keyboard_moves_between_slides(page) -> None:
    """AC-D3.5: the down arrow reaches the next slide and the number keys jump."""
    page.keyboard.press("ArrowDown")
    page.wait_for_function(
        "document.querySelector('#loop').getBoundingClientRect().top < innerHeight * 0.45", timeout=5000
    )
    page.keyboard.press("7")
    page.wait_for_function(
        "document.querySelector('#proof').getBoundingClientRect().top < innerHeight * 0.45", timeout=5000
    )


def test_drill_down_opens_with_log_and_report(page) -> None:
    """AC-D3.1: a scenario tile opens its log and report, and Escape returns to the slides."""
    page.goto(PAGE + "#run-rollback_fails")
    page.wait_for_timeout(300)
    assert page.locator("#run-rollback_fails").is_visible()
    assert "ESCALATED" in page.locator("#run-rollback_fails .rep").inner_text()
    assert "restart_service" in page.locator("#run-rollback_fails .log").inner_text()
    page.keyboard.press("Escape")
    page.wait_for_function("location.hash === '#proof'")
    assert page.locator("#proof").is_visible()


def test_glossary_terms_get_tooltips(page) -> None:
    """AC-D4.1: terms on the slides are focusable, and focus shows the plain-words meaning from the one glossary."""
    page.wait_for_timeout(300)
    assert page.locator("#main abbr.g-t").count() >= 6
    term = page.locator("#safety abbr.g-t").first
    term.focus()
    tip = page.locator("#tip")
    assert tip.is_visible()
    glossary = page.evaluate("window.DECK.glossary.map(g => g.term)")
    assert tip.locator("b").inner_text() in glossary
    page.keyboard.press("Escape")
    assert not tip.is_visible()


def test_run_view_has_nav_legend_and_full_text(page) -> None:
    """AC-D4.3, AC-D4.4: the run view has previous, next and overview buttons, a legend, and no clipped log."""
    page.goto(PAGE + "#run-clean")
    page.wait_for_timeout(300)
    nav = page.locator("#run-clean .dnav").inner_text()
    assert "Overview" in nav and "Previous run" in nav and "Next run" in nav
    page.locator("#run-clean .dnav a", has_text="Next run").click()
    page.wait_for_function("location.hash === '#run-rollback_fails'")
    assert page.locator("#run-rollback_fails .lg").count() == 8  # AC-DR5.1: 4 types, 3 categories, the ring
    assert "failed or denied" in page.locator("#run-rollback_fails .legend").inner_text()
    assert page.evaluate(
        "(() => { const l = document.querySelector('#run-rollback_fails .log');"
        " return l.scrollHeight <= l.clientHeight + 1 })()"
    )
    page.locator("#run-rollback_fails .dnav a", has_text="Overview").click()
    page.wait_for_function("location.hash === '#proof'")


def test_architecture_tabs_switch_the_diagram(page) -> None:
    """AC-DR4.4: the architecture slide shows one diagram at a time, and the deployment tab shows the C4 deployment."""
    page.wait_for_timeout(300)
    assert "c4-containers" in page.locator("#archimg").get_attribute("src")
    page.locator("#arch .tab", has_text="Deployment").click()
    assert "c4-deployment" in page.locator("#archimg").get_attribute("src")
    page.wait_for_function(
        "document.querySelector('#archimg').complete && document.querySelector('#archimg').naturalWidth > 0"
    )
