"""AC-OR1 to AC-OR4: the journey report is the one report page; the old views are gone."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

from incident_agent.journey import cases
from incident_agent.journey.build import build_case
from incident_agent.journey.checks import case_problems
from incident_agent.report.render import render
from incident_agent.report.schema import IncidentReport

ROOT = Path(__file__).resolve().parents[2]
DELETED = ("web", "markdown", "view", "glance", "css", "icons", "export", "page")
# an import of a deleted view, as a module path or as a name from the report package
IMPORT = re.compile(
    rf"incident_agent\.report\.({'|'.join(DELETED)})\b|from incident_agent\.report import .*\b({'|'.join(DELETED)})\b"
)


def test_ac_or1_deleted_views_and_their_tests_are_gone():
    """AC-OR1: the 8 modules and their test are gone and nothing imports them."""
    for name in DELETED:
        assert not (ROOT / "src" / "incident_agent" / "report" / f"{name}.py").exists(), name
    assert not (ROOT / "tests" / "unit" / "test_visual_report.py").exists()
    this = Path(__file__).resolve()
    files = [
        ROOT / "run.py",
        *(ROOT / "src").rglob("*.py"),
        *(ROOT / "tests").rglob("*.py"),
        *(ROOT / "scripts").rglob("*.py"),
    ]
    hits = [str(p) for p in files if p.resolve() != this and IMPORT.search(p.read_text())]
    assert hits == []


def test_ac_or2_run_py_writes_report_json_and_journey_html(tmp_path, monkeypatch):
    """AC-OR2: the offline run folder holds report.json and the journey report.html, and nothing else."""
    spec = importlib.util.spec_from_file_location("run_cli", ROOT / "run.py")
    run_cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run_cli)
    monkeypatch.setattr(run_cli, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["run.py", "--offline", "--quiet", "--scenario", "clean"])
    assert run_cli.main() == 0
    folders = list((tmp_path / "runs").iterdir())
    assert len(folders) == 1
    assert sorted(p.name for p in folders[0].iterdir()) == ["report.html", "report.json"]
    assert "<html" in (folders[0] / "report.html").read_text().lower()


def test_ac_or3_every_case_renders_with_no_problems():
    """AC-OR3: each case renders its journey files and passes the journey checks."""
    for name in cases.case_names():
        report = cases.report_for(name)
        journey = build_case(report, name)
        assert {"report.html", "index.html", "issue.html", "notify.html"} <= set(journey.files), name
        assert case_problems(report, journey) == [], name


def test_ac_or4_report_schema_and_plain_text_render_are_unchanged():
    """AC-OR4: the report round-trips through its dict and render() still prints text."""
    report = cases.report_for("clean")
    assert IncidentReport.from_dict(report.to_dict()).to_dict() == report.to_dict()
    text = render(report)
    assert isinstance(text, str) and text.strip()
