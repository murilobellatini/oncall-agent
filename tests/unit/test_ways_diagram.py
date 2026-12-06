"""The ways-of-working diagram follows the board names, the real checks and the docs (no network, no cost)."""

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "board"))
import sync_board as board_names  # noqa: E402
from sync_board import AGENT_TURN, COLUMNS, OWNER_TURN  # noqa: E402

spec = importlib.util.spec_from_file_location("make_diagrams", ROOT / "scripts" / "generators/make_diagrams.py")
assert spec and spec.loader
md = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md)

CI = (
    "".join(f.read_text() for f in sorted((ROOT / ".github" / "workflows").glob("*.yml")))
    + (ROOT / "scripts" / "dev.sh").read_text()
    + (ROOT / "scripts" / "hooks" / "pre-push").read_text()
)


def columns(svg: str) -> list[tuple[str, str, str]]:
    """Return (title, turn, stroke) for each column box, in drawing order."""
    pattern = r'<g class="col" data-turn="(\w+)" data-stroke="(#\w+)">.*?<text[^>]*>([^<]+)</text></g>'
    return [(m[2], m[0], m[1]) for m in re.findall(pattern, svg)]


def test_six_columns_in_order_with_turn_colours() -> None:
    """AC-W1.1: columns follow COLUMNS and carry the turn colour."""
    found = columns(md.ways_of_working())
    assert [c[0] for c in found] == list(COLUMNS)
    for title, turn, _stroke in found:
        expected = "owner" if title in OWNER_TURN else "agent" if title in AGENT_TURN else "none"
        assert turn == expected
    strokes = {turn: stroke for _, turn, stroke in found}
    assert strokes["owner"] != strokes["agent"]


def test_gates_moves_and_send_back() -> None:
    """AC-W1.2: gates 0, 1, 2, the agent's two moves and the send-back arrow."""
    svg = md.ways_of_working()
    assert re.findall(r'data-gate="(\d)"', svg) == ["0", "1", "2"]
    assert svg.count('data-move="agent"') == 2
    assert 'data-send-back="1"' in svg


def test_three_views() -> None:
    """AC-W1.3: Backlog, Board and Your turn views."""
    svg = md.ways_of_working()
    views = re.findall(r'<g class="view">.*?<text[^>]*>([^<]+)</text>', svg)
    assert views == [f"{board_names.BACKLOG} list", "Board", "Your turn"]


def test_titles_are_columns_and_no_old_name() -> None:
    """AC-W2.1: every column-like title is a column; the legacy check passes on SVG and generator."""
    legacy_spec = importlib.util.spec_from_file_location("cl", ROOT / "scripts" / "checks/check_code.py")
    assert legacy_spec and legacy_spec.loader
    legacy = importlib.util.module_from_spec(legacy_spec)
    legacy_spec.loader.exec_module(legacy)
    svg = md.ways_of_working()
    assert not legacy.LEGACY.search(svg)
    assert not legacy.LEGACY.search((ROOT / "scripts" / "generators/make_diagrams.py").read_text())
    assert {c[0] for c in columns(svg)} <= set(COLUMNS)


def test_renamed_column_shows_up(monkeypatch) -> None:
    """AC-W2.2: a new name in board_names reaches the SVG with no other edit."""
    renamed = tuple("Triage" if c == board_names.BACKLOG else c for c in COLUMNS)
    monkeypatch.setattr(md, "COLUMNS", renamed)
    monkeypatch.setattr(md, "OWNER_TURN", frozenset({"Triage", board_names.SPEC_REVIEW, board_names.ACCEPTANCE}))
    assert columns(md.ways_of_working())[0][0] == "Triage"


def test_real_enforcements_exist_and_run_in_ci() -> None:
    """AC-W3.1: a real check has its file, and a check script appears in CI or the pre-push hook."""
    real = [e for e in md.ENFORCEMENTS if e[3] == "real"]
    assert real
    for _column, label, ref, _status in real:
        path = Path(ref.split()[0])
        assert (ROOT / path).exists(), f"{label}: {ref} is missing"
        if path.name.startswith("check_"):
            assert path.name in CI, f"{label}: {ref} runs nowhere"


def test_planned_is_dashed_and_must_not_exist() -> None:
    """AC-W3.2: a planned check is dashed with the word planned; one whose script exists is rejected."""
    planned = [(board_names.SPEC_REVIEW, "Future check", "scripts/not_built_yet.py", "planned")]
    svg = md.ways_of_working(planned)
    assert "Future check (planned)" in svg
    assert 'stroke-dasharray="6 5"' in svg.split("Future check")[0].rsplit("<rect", 1)[1]
    for _c, _l, ref, _s in planned:
        assert not (ROOT / ref).exists()
    bad = [(board_names.SPEC_REVIEW, "Built", "scripts/checks/check_code.py nesting", "planned")]
    try:
        md.ways_of_working(bad)
    except ValueError as err:
        assert "already exists" in str(err)
    else:
        raise AssertionError("a planned check that exists must be rejected")


def test_check_list_covers_the_named_checks() -> None:
    """AC-W3.3: build gate, docstrings, link check, legacy names, spec pair, nesting."""
    refs = {e[2] for e in md.ENFORCEMENTS}
    for ref in (
        "scripts/checks/gates.py go",
        "scripts/checks/check_code.py docstrings",
        "scripts/checks/check_links.py",
        "scripts/checks/check_code.py legacy",
        "scripts/checks/check_spec_pair.py",
        "scripts/checks/check_code.py nesting",
    ):
        assert ref in refs, ref
    assert all(len(e[1].split()) <= 4 for e in md.ENFORCEMENTS)


def test_linked_from_docs() -> None:
    """AC-W4.1: README and sdd.md show the diagram, and the file exists."""
    for doc in ("README.md", "docs/sdd.md"):
        assert "ways-of-working.svg" in (ROOT / doc).read_text(), doc
    assert (ROOT / "docs" / "assets" / "diagrams" / "ways-of-working.svg").exists()
    assert (ROOT / "docs" / "assets" / "diagrams" / "dark" / "ways-of-working.svg").exists()


def test_banner_exists() -> None:
    """AC-W4.2: the ways banner has an icon, a title and a subtitle."""
    import json

    banner = next(
        b for b in json.loads((ROOT / "scripts" / "generators/banners.json").read_text()) if b["id"] == "ways"
    )
    assert banner["icon"] and banner["title"] and banner["subtitle"]
    assert (ROOT / "docs" / "assets" / "banners" / "ways.svg").exists()


def test_look_matches_the_other_diagrams() -> None:
    """AC-W5.1: 1280 wide, light and dark, animated, reduced motion respected."""
    svg = md.ways_of_working()
    assert 'width="1280"' in svg
    assert "prefers-color-scheme:dark" in svg
    assert 'class="flow"' in svg
    assert "prefers-reduced-motion:reduce" in svg


def test_committed_svg_is_current() -> None:
    """The committed SVG equals what the generator writes."""
    md.DARK = False
    assert (ROOT / "docs" / "assets" / "diagrams" / "ways-of-working.svg").read_text() == md.ways_of_working()


def test_board_enforcements_run_in_a_workflow() -> None:
    """AC-W3.1: the card and issue moves shown run in a GitHub workflow, not only in the local hook."""
    flows = "".join(p.read_text() for p in (ROOT / ".github" / "workflows").glob("*.yml"))
    assert "scripts/board/sync_board.py" in flows
    assert "def unticked(" in (ROOT / "scripts" / "board/sync_board.py").read_text()
    for _col, label, ref, _status in md.ENFORCEMENTS:
        if Path(ref).name in ("sync_board.py",):
            assert "sync_board.py" in flows, f"{label}: runs in no workflow"
