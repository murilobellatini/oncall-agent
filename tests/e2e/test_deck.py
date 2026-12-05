"""Browser tests of the one deck (docs/site/deck.html). Skipped when no Chromium is available (set CHROMIUM_PATH)."""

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
    pg.goto(PAGE + "?still")
    yield pg
    ctx.close()


def test_deck_loads_and_fills_numbers(page) -> None:
    """AC-OD3.1: no console errors, and every bound number is filled from the data."""
    page.wait_for_timeout(300)
    assert page.errors == []
    filled = (
        "[...document.querySelectorAll('[data-n]')].every(e => e.textContent.trim() && e.textContent !== 'undefined')"
    )
    assert page.evaluate(filled)


def test_no_horizontal_scroll(page) -> None:
    """AC-OD4.1: no slide scrolls sideways, on a phone or a laptop."""
    for n in range(1, 9):
        page.goto(PAGE + f"?still#{n}")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), n


def test_keys_and_buttons_move_between_the_eight_slides(page) -> None:
    """AC-OD1.1: the arrows and the buttons step through 8 slides and stop at both ends."""
    assert page.locator("#cnt").inner_text() == "1 / 8"
    page.keyboard.press("ArrowRight")
    assert page.locator("#cnt").inner_text() == "2 / 8"
    page.click("#n")
    assert page.locator("#cnt").inner_text() == "3 / 8"
    page.keyboard.press("ArrowLeft")
    page.click("#p")
    assert page.locator("#p").is_disabled()
    page.goto(PAGE + "?still#8")
    assert page.locator("#n").is_disabled()


def test_slide_three_shows_all_four_scenarios_from_the_data(page) -> None:
    """AC-OD2.3b: four cards, one asked by the brief, three added; 3 resolved, 1 escalated, 0 unsafe."""
    page.goto(PAGE + "?still#3")
    assert page.locator("section.on .sc4").count() == 4
    assert page.locator("section.on .tg.asked").count() == 1 and page.locator("section.on .tg.added").count() == 3
    assert page.locator("section.on .sum b").all_inner_texts() == ["3", "1", "0"]
    assert page.locator("section.on [data-bm]").inner_text().strip() != ""


def test_report_opens_over_slide_six_and_closes(page) -> None:
    """AC-OD2.6: a click on the report card opens the overlay, Escape closes it, and the slide stays."""
    page.goto(PAGE + "?still#6")
    page.click("#repo")
    page.wait_for_function("document.getElementById('ov').classList.contains('on')")
    assert "report.html" in page.get_attribute("#ovf", "src")
    page.keyboard.press("Escape")
    page.wait_for_function("!document.getElementById('ov').classList.contains('on')")
    assert page.locator("#cnt").inner_text() == "6 / 8"
