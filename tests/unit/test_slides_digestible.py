"""Every slide stays inside the digestibility budget (CONSTITUTION: digestible slides)."""

from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = util.spec_from_file_location("cs", ROOT / "scripts" / "check_slides.py")
assert spec and spec.loader
cs = util.module_from_spec(spec)
spec.loader.exec_module(cs)


def test_slides_are_digestible() -> None:
    """Check that the slides of the one deck are digestible."""
    assert cs.violations(ROOT / "docs" / "site" / "deck.html") == []


def test_checker_catches_an_overloaded_slide(tmp_path: Path) -> None:
    """Check that checker catches an overloaded slide."""
    page = tmp_path / "p.html"
    cards = "".join('<div class="card">x</div>' for _ in range(6))
    page.write_text(f'<section id="s"><h2>one two three</h2>{cards}</section>')
    assert any("cards 6" in v for v in cs.violations(page))


def test_deck_slide_one_links_the_guide_inside_the_budget() -> None:
    """AC-DR7.2: slide 1 links the run-it-yourself guide and the deck stays inside the budget (AC-DR2.4)."""
    deck = ROOT / "docs" / "site" / "deck.html"
    page = deck.read_text()
    recap = page.split('<section id="recap"')[1].split("</section>")[0]
    assert "docs/run-it-yourself.md" in recap
    assert cs.violations(deck) == []
