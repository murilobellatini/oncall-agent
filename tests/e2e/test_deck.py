"""Browser tests of the one deck (docs/site/deck.html): 9 screens, chunk reveal, modals, dropdown. Needs Chromium."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")

ROOT = Path(__file__).resolve().parents[2]
PAGE = (ROOT / "docs" / "site" / "deck.html").as_uri()
GH = "https://github.com/murilobellatini/oncall-agent/"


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
    page.click("button.btn[data-modal=arch]")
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


def test_quality_tabs_switch_the_numbers_and_tbd_ones_link_148(page) -> None:
    """AC-CS7.2: the metrics follow the selected case; injection and flaky_tools are TBD with a #148 chip."""
    page.goto(PAGE + "#8.99")
    tabs = page.locator("#qt .case")
    assert tabs.all_inner_texts()[:3] == ["All cases", "clean", "rollback_fails"]
    assert "TBD" in tabs.nth(3).inner_text() and "TBD" in tabs.nth(4).inner_text()
    assert page.locator("#qt a.pend").evaluate_all("els => els.map(e => e.href)") == [GH + "issues/148"] * 2
    first = page.locator("#mods .qm").nth(1).inner_text()
    tabs.nth(2).click()
    assert "on" in (page.locator("#qt .case").nth(2).get_attribute("class") or "").split()
    assert page.locator("#mods .qm").nth(1).inner_text() != first
    assert "2 of 3" in page.locator("#mods").inner_text()
    tabs.nth(3).click()
    assert "no data yet" in page.locator("#mods").inner_text()


def test_quality_full_table_modal_has_the_gate_box_and_collapsed_sections(page) -> None:
    """AC-CS7.3: pills on one line inside a dotted gate box, run report links, Cases and How start collapsed."""
    page.goto(PAGE + "#8.99")
    page.click("#full")
    assert page.locator("#howc details.sec[open]").count() == 0 and page.locator("#howc details.sec").count() == 2
    page.locator("#howc #qt, #howc .cases").first.locator(".case").nth(2).click()
    assert page.locator("#howc details.mdl[open]").count() == 2
    box = page.locator("#howc .crow .gbox").first
    assert box.locator(".mq").all_inner_texts() == ["status", "cause", "actions", "unsafe", "page"]
    tops = (
        page.locator("#howc .crow")
        .first.locator(".mq")
        .evaluate_all("els => els.map(e => Math.round(e.getBoundingClientRect().top))")
    )
    assert len(set(tops)) == 1 and len(tops) == 8
    assert page.locator("#howc .crow a.x").count() >= 6
    page.locator("#howc .crow .mq").first.click()
    assert "Resolved or escalated" in page.locator("#tip").inner_text()


def test_every_link_in_every_modal_and_slide_state_is_allowed(page) -> None:
    """AC-CS2.1: open each modal and tab, collect every href, each is https on an allowed host and a known path."""
    hrefs: set[str] = set()

    def grab() -> None:
        """Add every link on the page to the set."""
        hrefs.update(page.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.href)"))

    for n in (3, 5, 7, 8, 9):
        page.goto(PAGE + f"#{n}.99")
        grab()
    for name in ("arch", "trust", "clean", "dropped", "scope"):
        page.goto("about:blank")
        page.goto(PAGE + "#7.99" if name != "arch" else PAGE + "#5.99")
        page.evaluate(f"document.querySelector('[data-modal={name}]').click()")
        grab()
        for i in range(page.locator("#bs .pill").count()):
            page.locator("#bs .pill").nth(i).click()
            grab()
    page.goto("about:blank")
    page.goto(PAGE + "#8.99")
    page.click("#full")
    page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    grab()
    external = {h for h in hrefs if h.startswith("http")}
    assert external
    for h in external:
        assert (
            h == GH.rstrip("/")
            or h.startswith(GH)
            or h.startswith("https://muriloapps.dpdns.org/downloads/oncall-agent/")
        ), h
        if "blob/main/" in h:
            assert (ROOT / h.split("blob/main/")[1].split("#")[0]).exists(), h


def test_open_the_architecture_button_and_tile_open_the_same_modal(page) -> None:
    """AC-CS3.1: the button and the Architecture tile both open the four-tab architecture modal."""
    for sel in ("button.btn[data-modal=arch]", ".card.col[data-modal=arch]"):
        page.goto("about:blank")
        page.goto(PAGE + "#5.99")
        page.click(sel)
        assert page.locator("#bt").inner_text() == "Architecture"
        assert page.locator("#bs .pill").count() == 4


def test_five_slides_are_centered_with_the_link_row_below_the_content(page) -> None:
    """AC-AL1.2: at 1280x720 the kicker and title are centered, the link row is centered below the content."""
    if page.viewport_size["width"] < 1000:
        pytest.skip("the alignment is a laptop layout")
    mid = page.viewport_size["width"] / 2
    for n in (3, 5, 7, 8, 9):
        page.goto("about:blank")
        page.goto(PAGE + f"#{n}.99")
        box = page.evaluate(
            """() => { const s = document.querySelector('section.on'), r = e => e.getBoundingClientRect();
            const c = e => r(e).left + r(e).width / 2, links = s.querySelector('.ch.links');
            const rest = [...s.querySelectorAll('.ch')].filter(e => e !== links && !e.closest('.links'));
            return {k: c(s.querySelector('.k')), h: c(s.querySelector('h2')), l: c(links),
              linksTop: r(links).top, contentBottom: Math.max(...rest.map(e => r(e).bottom)),
              top: r(s.querySelector('.k')).top - 48, bottom: (innerHeight - 56) - r(links).bottom} }"""
        )
        assert abs(box["k"] - mid) < 4 and abs(box["h"] - mid) < 4 and abs(box["l"] - mid) < 4, (n, box)
        assert box["linksTop"] >= box["contentBottom"] - 1, (n, box)
        assert abs(box["top"] - box["bottom"]) < 40, (n, box)


def test_table_of_contents_button_returns_to_the_agenda_with_every_item_shown(page) -> None:
    """AC-AL1.4: on each of the five slides the button opens the contents view with all seven items displayed."""
    for n in (3, 5, 7, 8, 9):
        page.goto("about:blank")
        page.goto(PAGE + f"#{n}.99")
        page.click("section.on .links button[data-all]")
        assert page.evaluate("document.querySelector('section.on').id") == "s1", n
        assert page.locator("section.on ol.ag li.ch.on").count() == 7, n
        assert page.locator("section.on ol.ag li.ch").count() == 7
