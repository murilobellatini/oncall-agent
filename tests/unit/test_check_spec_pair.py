"""The spec pair check: one PRD and one SPEC per issue (specs/releases/SPEC-v0.15.0.md R1, R3, R5)."""

import importlib.util
from pathlib import Path

path = Path(__file__).parents[2] / "scripts" / "checks/check_spec_pair.py"
spec = importlib.util.spec_from_file_location("check_spec_pair", path)
assert spec and spec.loader
pair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pair)

PRD = "specs/releases/PRD-v9.1.0.md"
SPEC = "specs/releases/SPEC-v9.1.0.md"
AC = "- **AC-X1.1** Given a, then b. *Test: `unit/test_x`*\n"


def write(root: Path, name: str, issue: int = 7, version: str = "9.1.0", other: str = "", body: str = "") -> None:
    """Write one front-matter file under root."""
    kind, link = ("PRD", "spec") if name.startswith("PRD") else ("SPEC", "prd")
    target = name.replace("PRD", "SPEC") if kind == "PRD" else name.replace("SPEC", "PRD")
    text = f"---\ntype: {kind}\nissue: {issue}\nversion: {version}\n{link}: {other or target}\n---\n# t\n{body}"
    out = root / "specs" / "releases" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)


def make(root: Path, **kw: object) -> None:
    """Write a good pair, with overrides for the SPEC."""
    write(root, "PRD-v9.1.0.md")
    write(root, "SPEC-v9.1.0.md", body=str(kw.pop("body", AC)), **kw)  # type: ignore[arg-type]


def run(root: Path, text: str = "Closes #7", files: str | None = None, ready: bool = False) -> list[str]:
    """Run the check with the default files."""
    return pair.problems(text, (files or f"{PRD} {SPEC}").split(), root, "9.1.0", ready)


def test_good_pair_passes(tmp_path: Path) -> None:
    """A complete pair for the closed issue passes (AC-R3.5, AC-R1.1)."""
    make(tmp_path)
    assert run(tmp_path, ready=True) == []


def test_missing_spec_fails_and_names_it(tmp_path: Path) -> None:
    """A PR with only the PRD fails and says SPEC is missing (AC-R3.1)."""
    make(tmp_path)
    bad = run(tmp_path, files=PRD)
    assert bad and "no SPEC-v*.md" in bad[0] and "#7" in bad[0]


def test_missing_prd_fails(tmp_path: Path) -> None:
    """A PR with only the SPEC fails and says PRD is missing (AC-R3.1)."""
    make(tmp_path)
    assert "no PRD-v*.md" in run(tmp_path, files=SPEC)[0]


def test_issue_mismatch_shows_both_values(tmp_path: Path) -> None:
    """A SPEC for another issue fails and shows both numbers (AC-R3.2, AC-R1.2)."""
    write(tmp_path, "PRD-v9.1.0.md")
    write(tmp_path, "SPEC-v9.1.0.md", issue=8, body=AC)
    assert any("PRD says issue 7, SPEC says issue 8" in p for p in run(tmp_path))


def test_pr_issue_differs_from_pair(tmp_path: Path) -> None:
    """A pair for #7 in a PR that closes #9 fails (AC-R3.2)."""
    make(tmp_path)
    assert any("closes #9" in p for p in run(tmp_path, text="Closes #9"))


def test_version_mismatch_fails(tmp_path: Path) -> None:
    """Two files with different versions fail (AC-R3.2)."""
    write(tmp_path, "PRD-v9.1.0.md")
    write(tmp_path, "SPEC-v9.0.0.md", version="9.0.0", body=AC)
    bad = run(tmp_path, files="specs/releases/PRD-v9.1.0.md specs/releases/SPEC-v9.0.0.md")
    assert any("differ in version" in p for p in bad)


def test_header_version_must_match_filename(tmp_path: Path) -> None:
    """A header that disagrees with its file name fails (AC-R1.2)."""
    write(tmp_path, "PRD-v9.1.0.md")
    write(tmp_path, "SPEC-v9.1.0.md", version="9.2.0", body=AC)
    assert any("says version 9.2.0" in p for p in run(tmp_path))


def test_spec_must_link_prd(tmp_path: Path) -> None:
    """A SPEC that names no PRD fails (AC-R3.3)."""
    write(tmp_path, "PRD-v9.1.0.md")
    write(tmp_path, "SPEC-v9.1.0.md", other="PRD-v1.0.0.md", body=AC)
    assert any("does not link PRD-v9.1.0.md" in p for p in run(tmp_path))


def test_ac_without_test_fails_and_names_it(tmp_path: Path) -> None:
    """An AC with no test is named (AC-R3.4)."""
    make(tmp_path, body="- **AC-X1.2** Given a, then b.\n")
    assert any("AC-X1.2 names no test" in p for p in run(tmp_path))


def test_planned_and_manual_tests_are_allowed(tmp_path: Path) -> None:
    """A planned or manual test still counts as named (AC-R3.4)."""
    make(tmp_path, body="- **AC-X1.1** a. *Test: planned*\n- **AC-X1.2** b. *Test: manual (close)*\n")
    assert run(tmp_path) == []


def test_ready_pr_version_must_equal_version_file(tmp_path: Path) -> None:
    """On a ready PR the version equals VERSION; on a draft it is skipped (AC-R3.5)."""
    make(tmp_path)
    assert any("VERSION" in p for p in pair.problems("Closes #7", [PRD, SPEC], tmp_path, "9.0.0", True))
    assert pair.problems("Closes #7", [PRD, SPEC], tmp_path, "9.0.0", False) == []


def test_two_closed_issues_fail(tmp_path: Path) -> None:
    """A PR that closes two issues fails the one-issue rule."""
    make(tmp_path)
    assert any("exactly one" in p for p in run(tmp_path, text="Closes #7 Closes #8"))


def test_issue_text_links_both_files() -> None:
    """The issue text must link both files (AC-R5.1)."""
    both = "[PRD](https://x/blob/b/specs/releases/PRD-v9.1.0.md) [SPEC](https://x/blob/b/specs/releases/SPEC-v9.1.0.md)"
    assert pair.links_missing(both, "9.1.0") == []
    assert pair.links_missing("[PRD](https://x/specs/releases/PRD-v9.1.0.md)", "9.1.0") == ["SPEC-v9.1.0.md"]


def test_real_pair_of_this_release_passes() -> None:
    """The repo's own pair for #47 passes the check (AC-R1.1)."""
    root = Path(__file__).parents[2]
    files = ["specs/releases/PRD-v0.15.0.md", "specs/releases/SPEC-v0.15.0.md"]
    assert pair.problems("Closes #47", files, root, "0.15.0", True) == []


def test_other_spec_files_in_the_diff_are_ignored(tmp_path: Path) -> None:
    """A migration PR that also touches old SPEC files still passes on its own pair (AC-R3.5)."""
    make(tmp_path)
    write(tmp_path, "SPEC-v1.0.0.md", issue=1, version="1.0.0")
    assert run(tmp_path, files=f"{PRD} {SPEC} specs/releases/SPEC-v1.0.0.md") == []


def test_bundle_pr_checks_the_pair_of_the_closed_issue(tmp_path: Path) -> None:
    """A PR with several pairs is judged on the pair whose issue it closes, not on the first one."""
    rel = tmp_path / "specs" / "releases"
    rel.mkdir(parents=True)
    for v, n in (("0.1.0", 1), ("0.1.1", 2)):
        for kind, other in (("PRD", "SPEC"), ("SPEC", "PRD")):
            key = "spec" if kind == "PRD" else "prd"
            (rel / f"{kind}-v{v}.md").write_text(
                f"---\nissue: {n}\nversion: {v}\n{key}: {other}-v{v}.md\n---\n- **AC-X1.1** a. *Test: `unit/test_x`*\n"
            )
    files = [f"specs/releases/{k}-v{v}.md" for v in ("0.1.0", "0.1.1") for k in ("PRD", "SPEC")]
    assert pair.problems("Closes #2", files, tmp_path, "0.1.1", True) == []
