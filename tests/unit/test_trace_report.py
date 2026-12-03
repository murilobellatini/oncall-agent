"""The traceability report reads every per-release SPEC and counts tasks per release (SPEC-v0.15.0 R2.3, R6.2)."""

import importlib.util
from pathlib import Path

path = Path(__file__).parents[2] / "scripts" / "trace_report.py"
spec = importlib.util.spec_from_file_location("trace_report", path)
assert spec and spec.loader
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


def tree(root: Path) -> None:
    """Write two release specs and a planned one."""
    (root / "specs" / "releases").mkdir(parents=True)
    (root / "specs" / "planned").mkdir()
    (root / "specs" / "releases" / "SPEC-v1.0.0.md").write_text(
        "- **AC1.1** a. *Test: `unit/test_a`*\n\n## Tasks\n- [x] one\n- [ ] two\n"
    )
    (root / "specs" / "releases" / "SPEC-v1.1.0.md").write_text("- **AC-B1.1** b. *Test: manual*\n## Tasks\n- [x] x\n")
    (root / "specs" / "planned" / "SPEC-later.md").write_text("- **AC-N1.1** n. *Test: planned*\n")


def test_rows_read_all_release_and_planned_files(tmp_path: Path) -> None:
    """Every AC of every file shows with its status (AC-R2.3)."""
    tree(tmp_path)
    got = {r[0]: r[3] for r in trace.rows({"unit/test_a": True}, tmp_path)}
    assert got == {"AC1.1": "pass", "AC-B1.1": "manual", "AC-N1.1": "planned"}


def test_failing_test_shows_fail(tmp_path: Path) -> None:
    """A failing test file marks its AC FAIL (AC-R2.3)."""
    tree(tmp_path)
    assert trace.rows({"unit/test_a": False}, tmp_path)[0][3] == "FAIL"


def test_tasks_counted_per_release(tmp_path: Path) -> None:
    """Done of total tasks per release, in version order (AC-R6.2)."""
    tree(tmp_path)
    assert trace.task_counts(tmp_path) == [("v1.0.0", 1, 2), ("v1.1.0", 1, 1)]


def test_task_table_is_markdown(tmp_path: Path) -> None:
    """The tasks table lists each release with done of total (AC-R6.2)."""
    tree(tmp_path)
    table = "\n".join(trace.task_table(tmp_path))
    assert "| v1.0.0 | 1 of 2 |" in table and "| v1.1.0 | 1 of 1 |" in table


def test_real_repo_has_rows_for_every_spec_file() -> None:
    """The real tree yields rows from more than one release file (AC-R2.3)."""
    root = Path(__file__).parents[2]
    assert len(trace.spec_files(root)) >= 6
    assert len(trace.rows({}, root)) > 40
