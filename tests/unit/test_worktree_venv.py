"""A new git worktree runs the scripts and hooks with the main checkout's venv (SPEC-v0.76.1 WV1)."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLEAN_ENV = {k: v for k, v in os.environ.items() if k != "PYTHON"}


def git(cwd: Path, *args: str) -> None:
    """Run git quietly in a folder."""
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True, capture_output=True
    )


def checkout_with_worktree(tmp: Path) -> tuple[Path, Path]:
    """Make a main checkout with dev.sh and a venv whose python prints 'main-venv', plus a worktree without .venv."""
    main = tmp / "main"
    (main / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "dev.sh", main / "scripts" / "dev.sh")
    shutil.copytree(ROOT / "scripts" / "lib", main / "scripts" / "lib")
    fake = main / ".venv" / "bin" / "python"
    fake.parent.mkdir(parents=True)
    fake.write_text('#!/bin/sh\necho main-venv "$@"\n')
    fake.chmod(0o755)
    git(main, "init", "-q", "-b", "main")
    git(main, "add", "scripts")
    git(main, "commit", "-qm", "init")
    tree = tmp / "tree"
    git(main, "worktree", "add", "-q", "-b", "fix/x", str(tree))
    return main, tree


def test_worktree_without_venv_uses_the_main_checkouts_venv(tmp_path: Path) -> None:
    """AC-WV1.1: dev.sh python in a worktree with no .venv runs the main checkout's python."""
    _, tree = checkout_with_worktree(tmp_path)
    assert not (tree / ".venv").exists()
    got = subprocess.run(
        [str(tree / "scripts" / "dev.sh"), "python", "a.py"], capture_output=True, text=True, cwd=tree, env=CLEAN_ENV
    )
    assert got.stdout.strip() == "main-venv a.py", got.stderr


def test_own_venv_wins_over_the_main_one(tmp_path: Path) -> None:
    """AC-WV1.2: a worktree with its own .venv keeps using it."""
    _, tree = checkout_with_worktree(tmp_path)
    own = tree / ".venv" / "bin" / "python"
    own.parent.mkdir(parents=True)
    own.write_text("#!/bin/sh\necho own-venv\n")
    own.chmod(0o755)
    got = subprocess.run(
        [str(tree / "scripts" / "dev.sh"), "python"], capture_output=True, text=True, cwd=tree, env=CLEAN_ENV
    )
    assert got.stdout.strip() == "own-venv", got.stderr


def test_pre_push_never_names_a_venv_path() -> None:
    """AC-WV1.3: the pre-push hook finds python through dev.sh, so it works in any worktree."""
    for name in ("pre-push", "pre-commit"):
        hook = (ROOT / "scripts" / "hooks" / name).read_text()
        assert ".venv/bin" not in hook and "scripts/dev.sh python" in hook, name


def test_trace_report_reuses_a_fresh_junit_file(tmp_path: Path) -> None:
    """AC-WV2.3: a junit file newer than every test and source file is reused, an older one is not."""
    import sys

    sys.path.insert(0, str(ROOT / "scripts" / "checks"))
    from trace_report import fresh_junit

    (tmp_path / "tests").mkdir()
    (tmp_path / "src").mkdir()
    code = tmp_path / "tests" / "t.py"
    code.write_text("x\n")
    xml = tmp_path / ".junit.xml"
    assert fresh_junit(tmp_path) is None
    xml.write_text("<testsuites/>")
    os.utime(code, (1, 1))
    assert fresh_junit(tmp_path) == xml
    os.utime(xml, (0, 0))
    assert fresh_junit(tmp_path) is None
