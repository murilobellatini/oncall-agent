"""Nothing outside the default of run.py changes (SPEC-v0.81.0 VN1 to VN3), against committed goldens."""

import importlib.util
import json
import re
import shutil

import pytest

from incident_agent.evaluation import compare
from incident_agent.journey.page import render_page
from incident_agent.journey.runs import render_runs, saved_runs
from incident_agent.report.schema import IncidentReport

from .verbose_util import CASES, GOLDEN, ROOT, folder, mask, run_py

FLOW = (ROOT / ".github" / "workflows" / "nightly-run.yml").read_text()


@pytest.mark.parametrize("case", CASES)
def test_quiet_run_is_byte_for_byte_the_golden(case, tmp_path, monkeypatch, capsys) -> None:
    """AC-VN1.1 and AC-VN1.2: report.json and the printed output equal the golden, and the page is today's page."""
    monkeypatch.chdir(ROOT)
    code, out = run_py(tmp_path, monkeypatch, capsys, *CASES[case], "--offline", "--quiet")
    assert code == 0
    f = folder(tmp_path)
    assert (f / "report.json").read_text() == (GOLDEN / f"{case}.json").read_text()
    assert mask(out) == (GOLDEN / f"{case}.txt").read_text()
    assert sorted(p.name for p in f.iterdir()) == ["report.html", "report.json"]
    report = IncidentReport.from_dict(json.loads((f / "report.json").read_text()))
    assert (f / "report.html").read_text() == render_page(report)


@pytest.mark.parametrize("case", CASES)
def test_verbose_run_keeps_the_same_report(case, tmp_path, monkeypatch, capsys) -> None:
    """AC-VN1.3: without --quiet, report.json is still the golden; verbose only adds files."""
    monkeypatch.chdir(ROOT)
    run_py(tmp_path, monkeypatch, capsys, *CASES[case], "--offline")
    f = folder(tmp_path)
    assert (f / "report.json").read_text() == (GOLDEN / f"{case}.json").read_text()
    assert (f / "verbose.json").exists()


def test_other_tools_ignore_a_verbose_file(tmp_path) -> None:
    """AC-VN2.1 and AC-VN2.2: saved runs, run pages and the golden compare give the same with a verbose.json beside."""
    runs = tmp_path / "bench" / "runs" / "m" / "clean"
    runs.mkdir(parents=True)
    shutil.copy(GOLDEN / "clean.json", runs / "1.json")
    before = saved_runs(tmp_path / "bench")
    out1 = tmp_path / "out1"
    render_runs(tmp_path / "bench", out1, say=lambda _: None)
    state = compare.golden_state("clean", GOLDEN)
    (runs / "verbose.json").write_text('{"verbose_version": 1}')
    (runs / "1.verbose.json").write_text("{}")
    assert saved_runs(tmp_path / "bench") == before
    out2 = tmp_path / "out2"
    render_runs(tmp_path / "bench", out2, say=lambda _: None)
    assert (out1 / "runs/m/clean/1/report.html").read_text() == (out2 / "runs/m/clean/1/report.html").read_text()
    assert compare.golden_state("clean", GOLDEN) == state


def test_only_run_py_and_its_page_know_the_file() -> None:
    """AC-VN2.1: no benchmark, samples, journey build, add or deck code names verbose.json."""
    users = [
        p for p in [*(ROOT / "src").rglob("*.py"), *ROOT.glob("scripts/**/*.py")] if "verbose.json" in p.read_text()
    ]
    assert {p.name for p in users} <= {"recorder.py"}


def test_the_contract_is_unchanged() -> None:
    """AC-VN2.3: schema_version is 3, the keys are the documented ones, from_dict ignores a stray key."""
    data = json.loads((GOLDEN / "clean.json").read_text())
    assert data["meta"]["schema_version"] == 3
    doc = (ROOT / "docs" / "reference" / "report-schema.md").read_text()
    for key in data:
        assert f"`{key}`" in doc, key
    assert IncidentReport.from_dict({**data, "verbose": {"x": 1}}).to_dict() == data


def test_the_nightly_still_fits_a_verbose_run(tmp_path, monkeypatch, capsys) -> None:
    """AC-VN3.1: scripted before real, two check_run.py calls, failure step, uploads report.json."""
    assert FLOW.index("Scripted run") < FLOW.index("Real LLM run")
    assert FLOW.count("check_run.py") == 2 and "nightly_issue.py" in FLOW
    assert "runs/*/report.json" in FLOW and "runs-scripted/*/report.json" in FLOW


def test_check_run_and_nightly_issue_work_on_a_verbose_folder(tmp_path, monkeypatch, capsys) -> None:
    """AC-VN3.2: check_run.py passes on a verbose run folder, and nightly_issue.py loads as before."""
    monkeypatch.chdir(ROOT)
    run_py(tmp_path, monkeypatch, capsys, "--scenario", "clean", "--offline")
    assert (folder(tmp_path) / "verbose.json").exists()
    spec = importlib.util.spec_from_file_location("check_run", ROOT / "scripts" / "checks" / "check_run.py")
    assert spec and spec.loader
    cr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cr)
    found = cr.latest_report("clean", tmp_path)
    assert found and found.name == "report.json" and cr.main("clean", tmp_path) == 0
    ni = (ROOT / "scripts" / "ci" / "nightly_issue.py").read_text()
    assert re.search(r"def report\(", ni) and "verbose" not in ni
