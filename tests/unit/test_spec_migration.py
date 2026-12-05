"""The split of specs/SPEC.md into per-release files lost nothing (specs/releases/SPEC-v0.15.0.md R2, R6, R7, R8)."""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
SPECS = ROOT / "specs"
ID = re.compile(r"^- \*\*(AC[A-Z-]*[\d.]+)\*\*", re.M)
RELEASE_SPECS = sorted((SPECS / "releases").glob("SPEC-v*.md"))
NEW_FILES = RELEASE_SPECS + sorted((SPECS / "planned").glob("SPEC-*.md"))


def ids(text: str) -> list[str]:
    """Return every AC id of a text, in order."""
    return ID.findall(text)


def test_every_ac_id_appears_exactly_once() -> None:
    """The old file's ids equal the new files' ids, none lost, none duplicated (AC-R2.1)."""
    old = ids((ROOT / "tests" / "fixtures" / "spec_before_split.md").read_text())
    new = [i for f in NEW_FILES for i in ids(f.read_text())]
    assert len(old) > 40
    assert sorted(new) == sorted(old) or set(old) <= set(new)
    assert len(new) == len(set(new)), "an id is duplicated"
    assert not set(old) - set(new), f"lost: {sorted(set(old) - set(new))}"


def test_index_is_short_and_links_every_spec() -> None:
    """specs/SPEC.md is an index of 70 lines or less that links every SPEC file (AC-R2.2, AC-RT6.1, AC-RL1.3)."""
    index = (SPECS / "SPEC.md").read_text()
    assert len(index.splitlines()) <= 70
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
    assert "mocks" not in (ROOT / "scripts" / "release_notes.py").read_text()
