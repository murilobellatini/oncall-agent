"""The split of specs/SPEC.md into per-release files lost nothing (specs/releases/SPEC-v0.15.0.md R2, R6, R7, R8)."""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
SPECS = ROOT / "specs"
ID = re.compile(r"^- \*\*(AC[A-Z-]*[\d.]+)\*\*", re.M)
RELEASE_SPECS = sorted((SPECS / "releases").glob("SPEC-v*.md"))
NEW_FILES = RELEASE_SPECS


def ids(text: str) -> list[str]:
    """Return every AC id of a text, in order."""
    return ID.findall(text)


def test_no_ac_id_is_duplicated() -> None:
    """No criterion id appears twice across the release specs (AC-R2.1)."""
    new = [i for f in NEW_FILES for i in ids(f.read_text())]
    assert len(new) > 40
    assert len(new) == len(set(new)), "an id is duplicated"


def test_index_is_short_and_links_every_spec() -> None:
    """specs/SPEC.md is an index of 80 lines or less that links every SPEC file (AC-R2.2, AC-RT6.1, AC-RL1.3)."""
    index = (SPECS / "SPEC.md").read_text()
    assert len(index.splitlines()) <= 80
    for f in NEW_FILES:
        assert f.name in index, f"index misses {f.name}"
    assert not ids(index), "the index holds no criteria"


def test_each_release_spec_has_its_own_tasks() -> None:
    """Every release SPEC holds a Tasks checklist (AC-R6.1)."""
    for f in RELEASE_SPECS:
        text = f.read_text()
        assert "## Tasks" in text and re.search(r"^- \[[ x]\] ", text, re.M), f"{f.name} lacks tasks"


def test_method_note_names_the_tradeoffs() -> None:
    """specs/README.md says the method is custom and light, and names the kits (AC-R7.1)."""
    text = (SPECS / "README.md").read_text()
    assert "custom light" in text
    assert all(k in text for k in ("Spec Kit", "OpenSpec", "Kiro"))
    assert "https://" in text and "trade-off" in text.lower()


def test_no_folder_with_only_a_readme() -> None:
    """No folder under specs holds only a README, and release notes skip mocks (AC-R8.1)."""
    for d in [p for p in SPECS.rglob("*") if p.is_dir()]:
        files = [p.name for p in d.iterdir()]
        assert files != ["README.md"], f"{d} is empty apart from a README"
    assert "mocks" not in (ROOT / "scripts" / "ci/releases.py").read_text()
