"""Browser tests of the answer deck (docs/deck.html). Skipped when no Chromium is available (set CHROMIUM_PATH)."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")

PAGE = (Path(__file__).resolve().parents[2] / "docs" / "deck.html").as_uri()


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
        "document.querySelector('#arch').getBoundingClientRect().top < innerHeight * 0.45", timeout=5000
    )
    page.keyboard.press("6")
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
