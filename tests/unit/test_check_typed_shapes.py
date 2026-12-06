"""v0.75.0 (#106): the typed-shapes check fails dict-list annotations and bare fixed words."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "checks"))

import check_typed_shapes as cts  # noqa: E402

WORDS = {"RESOLVED", "guard_decision"}


def test_ac_dl6_a_list_of_dicts_annotation_fails() -> None:
    """AC-DL6: list[dict[...]] in an annotation is a hit with file:line."""
    hits = cts.check_source("def f(x: list[dict[str, int]]) -> None:\n    pass\n", "a.py", WORDS)
    assert hits and hits[0].startswith("a.py:1: shape")


def test_ac_dl6_a_bare_fixed_word_fails_but_a_docstring_may_say_it() -> None:
    """AC-DL6: a fixed word as a string literal is a hit; the same word in a docstring is not."""
    bad = cts.check_source('status = "RESOLVED"\n', "a.py", WORDS)
    assert bad and "word 'RESOLVED'" in bad[0]
    assert cts.check_source('def f() -> None:\n    """Ends RESOLVED."""\n', "a.py", WORDS) == []


def test_ac_dl6_an_allowlisted_file_passes_and_a_stale_entry_fails(tmp_path: Path) -> None:
    """AC-DL6: the allowlist skips a file with a hit; an entry with no hit left fails."""
    layer = tmp_path / "src" / "incident_agent" / "core"
    layer.mkdir(parents=True)
    (layer / "x.py").write_text("def f(x: list[dict]) -> None:\n    pass\n")
    (layer / "y.py").write_text("def g() -> None:\n    pass\n")
    for sub in ("safety", "sim", "tools", "report", "llm"):
        (tmp_path / "src" / "incident_agent" / sub).mkdir()
    (tmp_path / "run.py").write_text('"""Run."""\n')
    assert cts.check_repo(tmp_path, allow={}) != []
    assert cts.check_repo(tmp_path, allow={"src/incident_agent/core/x.py": "wire format"}) == []
    stale = cts.check_repo(tmp_path, allow={"src/incident_agent/core/x.py": "a", "src/incident_agent/core/y.py": "b"})
    assert any("y.py has no hit left" in s for s in stale)


def test_ac_dl7_the_repo_passes_and_dev_sh_runs_the_check() -> None:
    """AC-DL7: no hit in the real code, and the lint step of dev.sh names the script."""
    assert cts.check_repo() == []
    assert "scripts/checks/check_typed_shapes.py" in (ROOT / "scripts" / "dev.sh").read_text()


def test_ac_dl8_run_py_is_read_by_the_docstring_check() -> None:
    """AC-DL8: the docstring check reads run.py by default and finds nothing missing."""
    import check_code as cd

    assert "run.py" in cd.DEFAULT_DIRS
    assert cd.missing_in_paths([ROOT / "run.py"]) == []


def test_ac_dl9_the_rule_and_the_readme_name_every_folder() -> None:
    """AC-DL9: the constitution states the rule once, stays at 900 words, and the src README lists each folder."""
    text = (ROOT / "CONSTITUTION.md").read_text()
    assert text.count("**Typed words and shapes:**") == 1 and len(text.split()) <= 900
    readme = (ROOT / "src" / "README.md").read_text()
    folders = [p.name for p in (ROOT / "src" / "incident_agent").iterdir() if p.is_dir() and p.name != "__pycache__"]
    assert all(f"`{name}/`" in readme for name in folders)
