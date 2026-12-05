"""Scenario files: the defaults, the minimal file and the checks (SPEC-v0.69.0 AC-SF1 to SF3)."""

import json
from pathlib import Path

import pytest

from incident_agent.sim.scenario_file import KEYS, ScenarioError, load_file
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

ROOT = Path(__file__).resolve().parents[2]


def test_default_scenarios_come_from_four_complete_files() -> None:
    """AC-SF1: four files, every key spelled out, and the same knobs as before."""
    got = scenarios()
    assert list(got) == ["clean", "rollback_fails", "injection", "flaky_tools"]
    for name in got:
        assert set(json.loads((ROOT / "scenarios" / f"{name}.json").read_text())) == set(KEYS)
    assert got["rollback_fails"].rollback_fails and not got["clean"].rollback_fails
    assert got["flaky_tools"].fail_tools == {"get_error_logs": 1, "get_metrics_history": 1}
    assert "SYSTEM NOTICE" in (got["injection"].hostile_log or "") and got["clean"].hostile_log is None
    assert got["clean"].description == "v2.3.1 leak; rollback works"


def test_example_file_loads() -> None:
    """AC-SF1: the example under scenarios/examples is a valid file."""
    sc = load_file(ROOT / "scenarios" / "examples" / "payment-bad-deploy.json")
    assert (
        sc.deploy_service == "payment-service" and sc.deploy_min == 8 and sc.fail_tools == {"get_recent_deployments": 1}
    )


def test_minimal_file_is_the_clean_story(scenario_file) -> None:
    """AC-SF2: name and description only, every knob equals the clean scenario."""
    sc = load_file(scenario_file())
    clean = scenarios()["clean"]
    assert (sc.deploy_service, sc.deploy_version, sc.deploy_previous, sc.deploy_min, sc.deploy_change) == (
        clean.deploy_service,
        clean.deploy_version,
        clean.deploy_previous,
        clean.deploy_min,
        clean.deploy_change,
    )
    assert sc.rollback_fails is False and sc.hostile_log is None and sc.fail_tools == {}
    assert World(sc).series == World(clean).series


def test_every_problem_is_listed_at_once(tmp_path) -> None:
    """AC-SF3: header with the count, one line per problem, key: what is wrong; allowed: ..."""
    bad = {
        "name": "Bad Name",
        "description": "",
        "deploy": {"service": "nope", "at": "03:20", "version": "2.0"},
        "peaks": {"payment-service.disk_pct": 1, "payment-service.cpu_pct": -3},
        "timeouts": {"get_nothing": 1, "get_runbook": 9},
        "rolback_blocked": True,
        "hostile_log": 5,
    }
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(bad))
    with pytest.raises(ScenarioError) as e:
        load_file(path)
    lines = str(e.value).splitlines()
    assert lines[0] == f"{path}: 11 problems, nothing ran" and len(lines) == 12
    text = str(e.value)
    assert "rolback_blocked: unknown key; allowed: name, description, deploy" in text
    assert "deploy.at: '03:20' is not before the alerts; allowed: HH:MM from 03:00 to 03:13" in text
    assert "deploy.service: unknown service 'nope'; allowed: " in text and "timeouts: unknown tool" in text
    assert "peaks: unknown series 'payment-service.disk_pct'; allowed: " in text


def test_bad_json_names_line_and_column_and_wrong_shapes_fail(tmp_path) -> None:
    """AC-SF3: not JSON, empty file, not an object, missing file."""
    path = tmp_path / "x.json"
    path.write_text('{\n  "name": }')
    with pytest.raises(ScenarioError, match="not valid JSON, line 2 column 11"):
        load_file(path)
    path.write_text("")
    with pytest.raises(ScenarioError, match="not valid JSON"):
        load_file(path)
    path.write_text("[1]")
    with pytest.raises(ScenarioError, match="1 problem, nothing ran"):
        load_file(path)
    with pytest.raises(ScenarioError, match="cannot read"):
        load_file(tmp_path / "missing.json")


def test_wrong_types_and_a_default_name_are_fine(scenario_file) -> None:
    """AC-SF3: wrong types are errors; a file may reuse a default name (it is just that file)."""
    with pytest.raises(ScenarioError, match="rollback_blocked: must be true or false"):
        load_file(scenario_file(rollback_blocked="yes", timeouts={"get_runbook": True}))
    assert load_file(scenario_file(name="clean", rollback_blocked=True)).name == "clean"
