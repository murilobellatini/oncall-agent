"""Every entry point answers --help with exit 0 and a Usage line, and runs nothing (no network, no cost)."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
PY = sorted(ROOT.glob("scripts/*/*.py"))
SH = [
    ROOT / "scripts" / "dev.sh",
    *ROOT.glob("scripts/*/*.sh"),
    *(p for p in (ROOT / "scripts" / "hooks").iterdir() if "." not in p.name),
]
SH = [p for p in SH if p.name != "ui.sh"]  # ui.sh is a library that other scripts source, not an entry point
ENTRY = [ROOT / "run.py", *PY, *SH]


def snapshot() -> dict[str, int]:
    """Modification time of every tracked-looking file where a script could write, to prove nothing was touched."""
    folders = [ROOT / d for d in ("docs", "specs", "scripts", "src", "tests", "runs")]
    return {
        str(p): p.stat().st_mtime_ns
        for d in folders
        if d.exists()
        for p in d.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


def test_every_script_is_listed() -> None:
    """AC-HP1.1: the list of entry points covers run.py, every script folder, dev.sh and the git hooks."""
    names = {p.name for p in ENTRY}
    assert {"run.py", "dev.sh", "merge_queue.py", "pre-push", "install-hooks.sh", "publish_pi.sh"} <= names
    assert len(ENTRY) >= 30


@pytest.mark.parametrize("script", ENTRY, ids=lambda p: str(p.relative_to(ROOT)))
def test_help_prints_usage_and_exits_zero(script: Path) -> None:
    """AC-HP1.2: `--help` exits 0 and prints a Usage line (a script with no tools on PATH, no key)."""
    cmd = [sys.executable, str(script), "--help"] if script.suffix == ".py" else ["bash", str(script), "--help"]
    done = subprocess.run(
        cmd, cwd=ROOT, capture_output=True, text=True, timeout=30, env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent"}
    )
    assert done.returncode == 0, done.stderr
    assert "usage" in done.stdout.lower(), done.stdout[:200]


def test_help_runs_nothing() -> None:
    """AC-HP1.3: after `--help` on every script, no file under docs, specs, scripts, src, tests or runs changed."""
    before = snapshot()
    for script in ENTRY:
        cmd = [sys.executable, str(script), "--help"] if script.suffix == ".py" else ["bash", str(script), "--help"]
        subprocess.run(
            cmd,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent"},
        )
    assert snapshot() == before


def test_merge_queue_help_does_not_start_the_queue() -> None:
    """AC-HP1.4: merge_queue.py --help prints its usage and never reaches gh (empty PATH would fail otherwise)."""
    done = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "board" / "merge_queue.py"), "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env={"PATH": ""},
    )
    assert done.returncode == 0 and "Usage" in done.stdout


def test_run_guide_and_handbook_explain_help() -> None:
    """AC-HP1.5: the run guide and the handbook say every script answers --help."""
    for name in ("run-it-yourself.md", "handbook.md"):
        text = (ROOT / "docs" / name).read_text()
        assert "--help" in text and "runs nothing" in text, name
