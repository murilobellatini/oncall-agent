"""Browser end-to-end tests of the slides (docs/site/index.html): they run before every release.

Needs Playwright and a Chromium: in CI `playwright install chromium`; locally set CHROMIUM_PATH
(for example /usr/bin/chromium). The tests skip when no browser is available.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")

PAGE = (Path(__file__).resolve().parents[2] / "docs" / "site" / "index.html").as_uri()


@pytest.fixture(scope="module")
def browser() -> Iterator[object]:
    """Browser."""
    with pw.sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--no-sandbox"])
        except Exception as exc:  # no browser installed
            pytest.skip(f"no Chromium available: {exc}")
        yield b
        b.close()


@pytest.fixture
def page(browser: object) -> Iterator[object]:
    """Page."""
    ctx = browser.new_context(viewport={"width": 393, "height": 800})  # type: ignore[attr-defined]
    pg = ctx.new_page()
    pg.errors = []  # type: ignore[attr-defined]
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))  # type: ignore[attr-defined]
    pg.on("console", lambda m: pg.errors.append(m.text) if m.type == "error" else None)  # type: ignore[attr-defined]
    pg.goto(PAGE + "?speed=4")  # 4x so the replays finish quickly
    yield pg
    ctx.close()


def test_loads_without_errors(page) -> None:
    """Check that loads without errors."""
    page.wait_for_timeout(500)
    assert page.errors == []


def test_landing_shows_the_agent_mode_and_it_changes(page) -> None:
    """Check that landing shows the agent mode and it changes."""
    first = page.locator("#mode").inner_text()
    page.wait_for_function("(first) => document.querySelector('#mode').textContent !== first", arg=first, timeout=15000)
    assert page.locator("#orb").get_attribute("data-mode") != "idle"


def test_no_horizontal_scroll_on_a_phone(page) -> None:
    """Check that no horizontal scroll on a phone."""
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def test_sound_is_on_by_default_and_can_be_muted(page) -> None:
    """Check that sound is on by default and can be muted."""
    assert page.locator("#snd").get_attribute("aria-pressed") == "true"
    page.locator("#snd").click()
    assert page.locator("#snd").get_attribute("aria-pressed") == "false"


def test_playground_resolves_the_clean_incident(page) -> None:
    """Check that playground resolves the clean incident."""
    page.locator("#play").scroll_into_view_if_needed()
    page.locator('.tab[data-k="clean"]').click()
    page.wait_for_function("document.querySelector('#pnow').textContent.startsWith('Resolved')", timeout=30000)


def test_playground_escalates_when_the_rollback_is_blocked(page) -> None:
    """Check that playground escalates when the rollback is blocked."""
    page.locator('.tab[data-k="rollback_fails"]').click()
    page.wait_for_function("document.querySelector('#pnow').textContent.startsWith('Escalated')", timeout=30000)


def test_guard_allows_a_safe_rollback_and_denies_an_invented_action(page) -> None:
    """Check that guard allows a safe rollback and denies an invented action."""
    page.locator("#gb").click()
    assert "Allowed" in page.locator("#gv2").inner_text()
    page.select_option("#gt", "drop_database")
    page.locator("#gb").click()
    assert "allowlist" in page.locator("#gv2").inner_text()


def test_tapping_the_agent_skips_to_the_next_mode(page) -> None:
    """Check that tapping the agent skips to the next mode."""
    page.wait_for_function("document.querySelector('#orb').dataset.mode === 'investigate'", timeout=15000)
    page.locator("#orb").click()
    page.wait_for_function("document.querySelector('#orb').dataset.mode !== 'investigate'", timeout=5000)


def test_every_slide_link_points_to_the_repo(page) -> None:
    """Check that every slide link points to the repo."""
    hrefs = page.eval_on_selector_all("[data-gh]", "els => els.map(e => e.href)")
    assert hrefs and all(h.startswith("https://github.com/murilobellatini/oncall-agent") for h in hrefs)
