"""The CI job `journey`: every case, every check, failures named by id (AC-JI1 to JI3)."""

from pathlib import Path

from incident_agent.journey import cases, cli
from incident_agent.journey.build import build_case
from incident_agent.journey.checks import case_problems

ROOT = Path(__file__).resolve().parents[2]


def test_ci_renders_samples_and_scenarios():
    """AC-JI1: the CI job runs the command on the committed samples and on fresh scenarios; the browser test runs with the heavy checks."""
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "scripts/dev.sh journey\n" in ci and "scripts/dev.sh journey --scripted" in ci
    assert "playwright install" in ci and "scripts/dev.sh test" in ci


def test_every_sample_and_scenario_passes_all_checks(tmp_path):
    """AC-JI1, JI2: no case has a problem; the command exits 0 for the samples and for the scripted scenarios."""
    for extra in ([], ["--scripted"]):
        assert cli.main([*extra, "--out", str(tmp_path)], root=tmp_path, env={}, out=lambda s: None) == 0


def test_failing_case_names_its_criterion_id():
    """AC-JI2: each broken rule shows its own id in front of the problem."""
    rep = cases.run_scripted("rollback_fails")
    rep.why_human = ""
    rep.summary = "x" * 300
    rep.steps = [s for s in rep.steps if s["type"] != "reasoning"]
    found = " ".join(case_problems(rep, build_case(rep)))
    for rule in ("AC-JA4", "AC-JW1", "AC-JO3"):
        assert rule in found, rule


def test_scenario_that_breaks_a_rule_fails_ci(tmp_path, monkeypatch):
    """AC-JI3: a case with an action that has no reasoning makes the command exit 1 and print AC-JO3."""
    real = cases.run_scripted("clean")
    real.steps = [s for s in real.steps if s["type"] != "reasoning"]
    monkeypatch.setattr(cases, "report_for", lambda name, **kw: real)
    lines: list[str] = []
    code = cli.main(["clean", "--out", str(tmp_path)], root=tmp_path, env={}, out=lines.append)
    assert code == 1 and any("AC-JO3" in x for x in lines) and any("failed" in x for x in lines)
