"""Shared helpers for the verbose run tests: run run.py in this process, mask clocks, read the goldens."""

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "tests" / "fixtures" / "golden_run"
CASES = {
    "clean": ["--scenario", "clean"],
    "rollback_fails": ["--scenario", "rollback_fails"],
    "injection": ["--scenario", "injection"],
    "flaky_tools": ["--scenario", "flaky_tools"],
    "payment-bad-deploy": ["--scenario-file", "scenarios/examples/payment-bad-deploy.json"],
}


def run_py(tmp_path: Path, monkeypatch, capsys, *argv: str) -> tuple[int, str]:
    """Run run.py main saving under tmp_path; returns (exit code, stdout)."""
    spec = importlib.util.spec_from_file_location("run_cli", ROOT / "run.py")
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["run.py", *argv])
    code = mod.main()
    return code, capsys.readouterr().out


def folder(tmp_path: Path) -> Path:
    """The one run folder under tmp_path/runs."""
    (found,) = (tmp_path / "runs").iterdir()
    return found


def mask(text: str) -> str:
    """Remove what changes between runs: clock stamps, tool seconds and the run folder time."""
    text = re.sub(r"(?m)^\d\d:\d\d:\d\d ", "", text)
    text = re.sub(r"took [\d.]+s", "took Ns", text)
    return re.sub(r"\d{8}-\d{6}", "STAMP", text)
