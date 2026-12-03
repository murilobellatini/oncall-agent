"""Every slide stays inside the digestibility budget (CONSTITUTION: digestible slides)."""

from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = util.spec_from_file_location("cs", ROOT / "scripts" / "check_slides.py")
assert spec and spec.loader
cs = util.module_from_spec(spec)
spec.loader.exec_module(cs)


def test_slides_are_digestible() -> None:
    """Check that slides are digestible."""
    assert cs.violations(ROOT / "docs" / "index.html") == []


def test_checker_catches_an_overloaded_slide(tmp_path: Path) -> None:
    """Check that checker catches an overloaded slide."""
    page = tmp_path / "p.html"
    cards = "".join('<div class="card">x</div>' for _ in range(6))
    page.write_text(f'<section id="s"><h2>one two three</h2>{cards}</section>')
    assert any("cards 6" in v for v in cs.violations(page))


def test_deck_slide_two_links_the_guide_inside_the_budget() -> None:
    """AC-Y4.1: slide 2 (Architecture) links the guide and the deck stays inside the budget."""
    deck = ROOT / "docs" / "deck.html"
    page = deck.read_text()
    arch = page.split('<section id="arch"')[1].split("</section>")[0]
    assert "docs/run-it-yourself.md" in arch
    assert cs.violations(deck) == []
