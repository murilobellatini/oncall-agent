"""Browser tests of the one deck (docs/site/deck.html): 9 screens, chunk reveal, modals, dropdown. Needs Chromium."""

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


@pytest.fixture(params=[(390, 800), (1280, 720)], ids=["phone", "desktop"])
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
    """AC-DV1.4: no console errors, and every bound number is filled from the data."""
    page.wait_for_timeout(300)
    assert page.errors == []
    assert page.evaluate(
        "[...document.querySelectorAll('[data-n]')].every(e => e.textContent.trim() && e.textContent !== 'undefined')"
    )


def test_landing_loops_its_states_and_next_opens_the_agenda(page) -> None:
    """AC-DV2.2: the state word changes by itself, the button opens the agenda."""
    first = page.locator("#mode").inner_text()
    page.wait_for_timeout(2300)
    assert page.locator("#mode").inner_text() != first
    page.click("#gob")
    assert page.locator("#cnt").inner_text() == "2 / 9"


def test_no_horizontal_scroll(page) -> None:
    """AC-DV7.1: no screen scrolls sideways, on a phone or a laptop."""
    for n in range(1, 10):
        page.goto(PAGE + f"#{n}.99")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), n


def test_next_reveals_one_chunk_at_a_time_and_back_undoes_it(page) -> None:
    """AC-DV7.1 and AC-DV7.2: one chunk per press, then the next screen; back hides one chunk, then goes back."""
    page.goto(PAGE + "#3.1")
    shown = "document.querySelectorAll('section.on .ch.on').length"
    assert page.evaluate(shown) == 1
    page.keyboard.press("ArrowRight")
    assert page.evaluate(shown) == 2
    page.keyboard.press("ArrowLeft")
    assert page.evaluate(shown) == 1
    page.keyboard.press("ArrowLeft")
    assert page.locator("#cnt").inner_text() == "2 / 9"
    assert page.evaluate("document.querySelectorAll('section.on .ch:not(.on)').length") == 0
    for _ in range(10):
        page.keyboard.press("ArrowRight")
    assert page.locator("#cnt").inner_text() == "4 / 9"


def test_architecture_modal_switches_its_four_tabs(page) -> None:
    """AC-DV4.2: the architecture modal opens with 4 tabs, each shows a diagram, Escape closes it."""
    page.goto(PAGE + "#5.99")
    page.click("[data-modal=arch]")
    assert page.locator("#bs .pill").all_inner_texts() == ["ReAct loop", "Containers", "Tools and sim", "Deployment"]
    page.click("#bs .pill >> nth=1")
    assert "c4-containers.svg" in page.get_attribute("#bd img", "src")
    page.keyboard.press("Escape")
    assert not page.evaluate("document.getElementById('ov').classList.contains('on')")


def test_demo_case_switch_opens_the_journey_of_that_case(page) -> None:
    """AC-DV3.2 and AC-DV8.4: the dropdown picks the case, the journey opens as 4 iframe tabs of its pages."""
    page.goto(PAGE + "#4.99")
    page.select_option("#cs", "clean")
    assert "gemini" in page.locator("#mc").inner_text()
    page.click("#oj")
    assert page.locator("#bs .pill").all_inner_texts() == ["Chat", "Report", "Issue", "Email"]
    assert "/journey/clean/index.html" in page.get_attribute("#bd iframe", "src")
    page.click("#bs .pill >> nth=1")
    assert "/journey/clean/report.html" in page.get_attribute("#bd iframe", "src")


def test_quality_tabs_are_live_or_disabled(page) -> None:
    """AC-DV7.8: clean and rollback_fails switch, injection and flaky_tools are disabled TBD."""
    page.goto(PAGE + "#8.99")
    tabs = page.locator("#qt .tab")
    assert [tabs.nth(i).is_disabled() for i in range(4)] == [False, False, True, True]
    tabs.nth(1).click()
    assert "on" not in (tabs.nth(1).get_attribute("class") or "").split()
    page.locator(".mc").nth(1).click()
    assert "live-runs/gemini-3.1-flash-lite" in page.locator("#bd").inner_html()
    page.click("#x")
    page.locator(".mq").first.click()
    assert "What this means" in page.locator("#bd").inner_text()


def test_quality_table_view_has_a_row_per_model_and_header_tips(page) -> None:
    """AC-VQ7.1: the switch shows the table; one row per model, headers have a tooltip, a row opens the modal."""
    page.goto(PAGE + "#8.99")
    page.locator("#vw .tab").nth(1).click()
    assert page.locator("#tbl tbody tr").count() == 3
    page.locator("#tbl th[data-g=gate]").click()
    assert "passes only if" in page.locator("#tip").inner_text()
    page.locator("#tbl tbody tr").nth(1).click()
    assert "What this means" in page.locator("#bd").inner_text()


def test_gate_header_is_not_covered_when_the_table_is_scrolled(page) -> None:
    """AC-MF2.1: on a phone, after a sideways scroll the Gate header is the top element at its centre."""
    if page.viewport_size["width"] > 700:
        pytest.skip("the sticky Model column is kept on wide screens")
    page.goto(PAGE + "#8.99")
    page.locator("#vw .tab").nth(1).click()
    page.locator(".tw").evaluate("e => { e.scrollLeft = 120 }")
    covered = page.locator("#tbl th[data-g=gate]").evaluate(
        "e => { const r = e.getBoundingClientRect();"
        " const t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);"
        " return !(e === t || e.contains(t)) }"
    )
    assert not covered
