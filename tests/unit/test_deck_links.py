"""Deck report links resolve after a publish; contents and GitHub links live in the footer (#150, SPEC-v0.80.0)."""

import json
import re
from pathlib import Path

from incident_agent.journey.cli import PI_BASE
from incident_agent.journey.runs import render_runs

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "docs" / "site"
DATA = json.loads((SITE / "deck-data.js").read_text().removeprefix("window.DECK=").rstrip().removesuffix(";"))


def _deck_urls() -> set[str]:
    """Every journey page the deck data links: each run page and the sample report."""
    urls = {r["page"] for m in DATA["rows"].values() for rs in m.values() for r in rs} | {DATA["report"]}
    return {u for u in urls if u}


def test_every_deck_page_link_is_a_file_the_journey_build_produces(tmp_path: Path) -> None:
    """AC-DL1.1: each `page` URL of deck-data.js maps to a file made by the journey build from the saved runs."""
    from incident_agent.journey.cli import main

    assert main(["--runs", "--out", str(tmp_path)], out=lambda _: None) == 0
    urls = _deck_urls()
    assert len(urls) > 5
    for url in urls:
        assert url.startswith(PI_BASE + "/"), url
        assert (tmp_path / url.removeprefix(PI_BASE + "/")).is_file(), url


def test_render_runs_makes_a_page_for_every_saved_run(tmp_path: Path) -> None:
    """AC-DL1.1: one page per saved benchmark run, at the path the deck links."""
    done, _ = render_runs(ROOT / "docs" / "benchmark", tmp_path, say=lambda _: None)
    assert done >= len([r for m in DATA["rows"].values() for rs in m.values() for r in rs])


def test_publish_script_renders_the_pages_it_publishes() -> None:
    """AC-DL1.2: the publish script renders the journey pages into its stage, so a publish never drops them."""
    sh = (ROOT / "scripts" / "ci" / "publish_pi.sh").read_text()
    assert 'journey --runs --out "$stage/journey"' in sh
    assert sh.index("journey --runs") < sh.index("rsync -rt")


def test_header_holds_the_github_link_and_the_footer_the_contents_button() -> None:
    """AC-RF3.1: the GitHub chip sits in the header next to the title; Table of contents stays in the footer."""
    html = (SITE / "deck.html").read_text()
    nav = re.search(r"<nav>(.*?)</nav>", html, re.S).group(1)
    head = re.search(r"<header>(.*?)</header>", html, re.S).group(1)
    assert 'id="toc" data-go="2" data-all' in nav and "Table of contents" in nav
    assert "github.com/murilobellatini/oncall-agent" not in nav and "#i-github" not in nav
    assert head.index("On-call agent") < head.index('href="https://github.com/murilobellatini/oncall-agent"')
    assert "#i-github" in head and "nav .t{display:none}" in (SITE / "deck.css").read_text()
    assert "hasAttribute('data-all')?maxC(i):1" in (SITE / "deck.js").read_text()
