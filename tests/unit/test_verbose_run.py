"""The verbose switch of run.py: on by default, --quiet turns it off, only run.py has it (SPEC-v0.81.0 VB1)."""

from .verbose_util import ROOT, folder, run_py


def test_default_run_saves_the_verbose_log(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB1.1: with no flag the folder holds report.json, report.html and verbose.json."""
    code, out = run_py(tmp_path, monkeypatch, capsys, "--offline")
    assert code == 0
    assert sorted(p.name for p in folder(tmp_path).iterdir()) == ["report.html", "report.json", "verbose.json"]
    assert "verbose.json" in out


def test_quiet_saves_no_verbose_log(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB1.2: --quiet writes no verbose.json, and the flag is in the options."""
    run_py(tmp_path, monkeypatch, capsys, "--offline", "--quiet")
    assert sorted(p.name for p in folder(tmp_path).iterdir()) == ["report.html", "report.json"]
    assert "--verbosity" in (ROOT / "run.py").read_text()


def test_only_run_py_records() -> None:
    """AC-VB1.3: no other script or module builds a RecordingAgent or knows the quiet flag."""
    others = [*ROOT.glob("scripts/**/*.py"), *(ROOT / "src").rglob("*.py")]
    for path in others:
        if path.name == "recorder.py":
            continue
        text = path.read_text()
        assert "RecordingAgent" not in text and "--quiet" not in text, path
    assert "RecordingAgent" in (ROOT / "run.py").read_text()
