"""Every slide stays inside the digestibility budget (CONSTITUTION: digestible slides)."""

from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = util.spec_from_file_location("cs", ROOT / "scripts" / "deck/check_slides.py")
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


def test_deck_stays_inside_the_budget_with_the_dense_allowance() -> None:
    """AC-DV1.5: the v2 deck passes the checker; only data-dense slides use the larger budget."""
    deck = ROOT / "docs" / "site" / "deck.html"
    assert cs.violations(deck) == []
    assert "data-dense" in deck.read_text()
