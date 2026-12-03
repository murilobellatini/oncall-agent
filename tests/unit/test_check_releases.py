"""The release consistency check (specs/releases/SPEC-v0.28.0.md RT3, RT4)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("check_releases", ROOT / "scripts" / "check_releases.py")
assert spec and spec.loader
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)

LOG = "# Changelog\n\n## 0.16.0 - 2026-01-01\n\nx\n\n## 0.15.0 - 2026-01-01\n\nx\n\n## 0.13.0 - 2026-01-01\n"


def repo(tmp: Path, versions: list[str], index: bool = True, spec_index: bool = True) -> Path:
    """Build a fake repo with PRD, SPEC and index rows for each version."""
    rel = tmp / "specs" / "releases"
    rel.mkdir(parents=True)
    rows, srows = "", ""
    for v in versions:
        (rel / f"PRD-v{v}.md").write_text("x")
        if v != "0.13.0":
            (rel / f"SPEC-v{v}.md").write_text("x")
        rows += f"| [v{v}](PRD-v{v}.md) | t |\n" if index else ""
        srows += f"| v{v} | #1 |\n" if spec_index else ""
    (rel / "README.md").write_text(rows)
    (tmp / "specs" / "SPEC.md").write_text(srows)
    return tmp


def test_pr_bump_without_changelog_entry_fails() -> None:
    """A VERSION bump with no CHANGELOG entry fails and names the version (AC-RT3.1)."""
    bad = cr.pr_problems("0.15.0", "0.17.0", LOG, set())
    assert any("0.17.0" in b and "CHANGELOG" in b for b in bad)


def test_pr_bump_to_an_existing_tag_fails() -> None:
    """A VERSION bump to a version that has a tag fails (AC-RT3.2)."""
    assert any("tag" in b for b in cr.pr_problems("0.13.0", "0.15.0", LOG, {"v0.15.0"}))
    assert cr.pr_problems("0.15.0", "0.15.0", LOG, {"v0.15.0"}) == []
    assert cr.pr_problems("0.15.0", "0.16.0", LOG, set()) == []


def test_missing_prd_fails(tmp_path: Path) -> None:
    """A version without its PRD fails (AC-RT4.1)."""
    root = repo(tmp_path, ["0.16.0", "0.15.0", "0.13.0"])
    (root / "specs/releases/PRD-v0.15.0.md").unlink()
    assert cr.file_problems(root, ["0.16.0", "0.15.0", "0.13.0"]) == ["releases: v0.15.0 has no PRD-v0.15.0.md"]


def test_spec_required_from_0_15_0_only(tmp_path: Path) -> None:
    """A missing SPEC fails from 0.15.0 on; older versions are exempt (AC-RT4.2)."""
    root = repo(tmp_path, ["0.16.0", "0.15.0", "0.13.0"])
    assert cr.file_problems(root, ["0.16.0", "0.15.0", "0.13.0"]) == []
    (root / "specs/releases/SPEC-v0.16.0.md").unlink()
    assert cr.file_problems(root, ["0.16.0", "0.13.0"]) == ["releases: v0.16.0 has no SPEC-v0.16.0.md"]


def test_missing_index_rows_fail(tmp_path: Path) -> None:
    """A version missing from either index fails; the SPEC index only for versions with a SPEC (AC-RT4.3)."""
    versions = ["0.16.0", "0.13.0"]
    root = repo(tmp_path, versions, index=False, spec_index=False)
    bad = cr.index_problems(root, versions)
    assert "releases: v0.16.0 is missing from specs/releases/README.md" in bad
    assert "releases: v0.16.0 is missing from specs/SPEC.md" in bad
    assert "releases: v0.13.0 is missing from specs/releases/README.md" in bad
    assert not any("v0.13.0" in b and "SPEC.md" in b for b in bad)


def test_remote_missing_tag_and_release_named() -> None:
    """With --remote, a version below VERSION without a tag or release fails, naming which (AC-RT4.4)."""
    bad = cr.remote_problems(["0.16.0", "0.15.0", "0.13.0"], "0.16.0", {"v0.13.0"}, {"v0.13.0", "v0.15.0"})
    assert bad == ["releases: v0.15.0 has no tag"]
    bad = cr.remote_problems(["0.15.0"], "0.16.0", {"v0.15.0"}, set())
    assert bad == ["releases: v0.15.0 has no release"]
    assert cr.remote_problems(["0.16.0"], "0.16.0", set(), set()) == []


def test_main_prints_each_problem_and_a_count(tmp_path: Path, capsys) -> None:
    """Problems print one per line with a count and exit 1; none prints ok (AC-RT4.5)."""
    root = repo(tmp_path, ["0.16.0", "0.15.0", "0.13.0"])
    (root / "specs/releases/PRD-v0.15.0.md").unlink()
    assert cr.run(root, "0.16.0", LOG, set(), None, None) == 1
    out = capsys.readouterr().out
    assert "releases: v0.15.0 has no PRD-v0.15.0.md" in out and "releases: failed, 1 problem" in out
    (root / "specs/releases/PRD-v0.15.0.md").write_text("x")
    assert cr.run(root, "0.16.0", LOG, set(), None, None) == 0
    assert "releases: ok, 3 versions" in capsys.readouterr().out


def test_the_real_repo_passes_offline() -> None:
    """The committed files are consistent: PRD, SPEC and both indexes for every version (AC-RT4.1 to AC-RT4.3)."""
    version = (ROOT / "VERSION").read_text().strip()
    log = (ROOT / "CHANGELOG.md").read_text()
    versions = cr.changelog_versions(log)
    assert version in versions
    assert cr.file_problems(ROOT, versions) + cr.index_problems(ROOT, versions) == []
