"""The legacy-name check passes on the repo and fails on an old name (no network)."""

import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("check_legacy_names", ROOT / "scripts" / "check_legacy_names.py")
assert spec and spec.loader
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)


def test_repo_is_clean() -> None:
    """No old column or board name remains in the repo."""
    assert legacy.find_hits(ROOT) == []


def test_old_name_is_found(tmp_path: Path) -> None:
    """A file holding an old name is reported with file and line."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "note.md").write_text("fine\nMove it to Go (Claude works) now\n")
    assert legacy.find_hits(tmp_path) == ["note.md:2: Move it to Go (Claude works) now"]


def test_loose_forms_fail_but_prose_passes(tmp_path: Path) -> None:
    """Loose forms such as 'in Go' fail; ordinary 'go ahead' does not."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "a.md").write_text("go ahead, Where to go, Go language\nthe card in Go\nOn Hold\n")
    assert [h.split(":")[1] for h in legacy.find_hits(tmp_path)] == ["2", "3"]
