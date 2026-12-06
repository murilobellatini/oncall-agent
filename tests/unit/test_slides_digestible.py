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


def test_the_five_restyled_slides_are_dense_and_inside_the_dense_budget() -> None:
    """AC-CS10.1: slides 1, 3, 5, 6 and 7 of the agenda are marked data-dense and stay inside its budget."""
    import re

    html = (ROOT / "docs" / "site" / "deck.html").read_text()
    for sid in ("s2", "s4", "s6", "s7", "s8"):
        assert re.search(rf'<section id="{sid}" data-dense', html), sid
    assert cs.DENSE == {"words": 120, "cards": 8, "links": 8}
    assert cs.violations(ROOT / "docs" / "site" / "deck.html") == []
