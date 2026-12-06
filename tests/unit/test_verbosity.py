"""The verbosity levels of run.py (SPEC-v0.82.0 VL1 to VL3); scripted model, no network."""

import subprocess
import sys

from .verbose_util import GOLDEN, ROOT, folder, mask, run_py


def test_default_is_normal_and_prints_the_trigger(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL1.1: with no flag the output has the alerts, the deploy and the line announcing the reasoning loop."""
    _, out = run_py(tmp_path, monkeypatch, capsys, "--offline")
    assert "TRIGGER: alerts fired" in out and "alert  payment-service" in out
    assert "deploy fraud-detection-service v2.3.1" in out
    assert out.index("REASONING LOOP") < out.index("[step 01]")


def test_normal_prints_each_step_and_the_report(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL1.2: reasoning, action, observation and tool of every step, then the final IncidentReport."""
    _, out = run_py(tmp_path, monkeypatch, capsys, "--offline")
    for kind in ("reasoning", "action", "observation", "guard decision"):
        assert f"] {kind}," in out
    assert "tool get_recent_deployments took" in out
    assert out.index("[step 01]") < out.index("=== INCIDENT REPORT")
    assert "model call 1" not in out


def test_normal_saves_the_verbose_log(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL1.3: normal still writes report.json, report.html and verbose.json."""
    run_py(tmp_path, monkeypatch, capsys, "--offline", "--verbosity", "normal")
    assert sorted(p.name for p in folder(tmp_path).iterdir()) == ["report.html", "report.json", "verbose.json"]


def test_quiet_is_todays_quiet_output(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL2.1: --verbosity quiet prints the golden output, saves no verbose.json, has no trigger block."""
    monkeypatch.chdir(ROOT)
    _, out = run_py(tmp_path, monkeypatch, capsys, "--scenario", "clean", "--offline", "--verbosity", "quiet")
    assert mask(out) == (GOLDEN / "clean.txt").read_text()
    assert "TRIGGER" not in out
    assert sorted(p.name for p in folder(tmp_path).iterdir()) == ["report.html", "report.json"]


def test_quiet_flag_is_an_alias(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL2.2: --quiet gives the same output as --verbosity quiet."""
    monkeypatch.chdir(ROOT)
    _, a = run_py(tmp_path / "a", monkeypatch, capsys, "--offline", "--quiet")
    _, b = run_py(tmp_path / "b", monkeypatch, capsys, "--offline", "--verbosity", "quiet")
    assert mask(a) == mask(b)


def test_full_prints_every_model_call(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL3.1: full has everything in normal plus the request and the response of each model call, live."""
    _, norm = run_py(tmp_path / "n", monkeypatch, capsys, "--offline")
    _, full = run_py(tmp_path / "f", monkeypatch, capsys, "--offline", "--verbosity", "full")
    calls = len(folder(tmp_path / "f").joinpath("verbose.json").read_text().split('"step":')) - 1
    assert full.count("request ---") == full.count("response ---") >= 8
    assert "model call 1: request" in full and '"system"' in full and '"usage"' in full
    assert "TRIGGER" in full and "=== INCIDENT REPORT" in full and "model call" not in norm
    assert calls >= 8


def test_full_keeps_the_report_and_the_log(tmp_path, monkeypatch, capsys) -> None:
    """AC-VL3.2: full saves the same report.json as normal and a verbose.json."""
    monkeypatch.chdir(ROOT)
    run_py(tmp_path, monkeypatch, capsys, "--scenario", "clean", "--offline", "--verbosity", "full")
    f = folder(tmp_path)
    assert (f / "report.json").read_text() == (GOLDEN / "clean.json").read_text()
    assert (f / "verbose.json").exists()


def test_help_and_only_run_py() -> None:
    """AC-VL3.3: --help lists the three levels, and no other module knows the flag."""
    out = subprocess.run([sys.executable, str(ROOT / "run.py"), "--help"], capture_output=True, text=True).stdout
    assert "--verbosity" in out and "{quiet,normal,full}" in out and "--quiet" in out
    for path in [*ROOT.glob("scripts/**/*.py"), *(ROOT / "src").rglob("*.py")]:
        assert "--verbosity" not in path.read_text(), path
