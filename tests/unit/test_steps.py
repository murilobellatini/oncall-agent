"""Typed steps: every step has a type and a category, set by the harness (AC-T1.x, AC-TS3.1)."""

import re

import pytest

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import ScriptedLLM, call
from incident_agent.report.steps import CATEGORIES, TYPES, Step
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

NAMES = ("clean", "rollback_fails", "injection", "flaky_tools")


def test_every_step_has_a_valid_type_and_category(run):
    """AC-TS1.1: all steps of all four scripted runs carry names from the one names file."""
    for name in NAMES:
        rep, _, _ = run(name)
        assert rep.steps, name
        assert [s["n"] for s in rep.steps] == sorted(s["n"] for s in rep.steps)
        for s in rep.steps:
            assert s["type"] in TYPES and s["category"] in CATEGORIES, s


def test_step_without_a_type_fails_on_purpose() -> None:
    """AC-TS1.1: failure path first, a step with no valid type or category cannot exist."""
    with pytest.raises(ValueError):
        Step(1, "thought", "read", "x")
    with pytest.raises(ValueError):
        Step(1, "action", "", "x")


def test_read_and_guarded_categories(run):
    """AC-TS1.2: read tools give category read; mutating tools and model page_oncall give guarded_action."""
    rep, _, _ = run("clean")
    by_tool = {(s["tool"], s["type"]): s["category"] for s in rep.steps if s["tool"]}
    assert by_tool[("get_recent_deployments", "action")] == "read"
    assert by_tool[("rollback_deployment", "action")] == "guarded_action"
    assert by_tool[("rollback_deployment", "guard_decision")] == "guarded_action"
    assert by_tool[("rollback_deployment", "observation")] == "guarded_action"
    assert by_tool[("submit_report", "action")] == "read"
    rep, _, _ = run("rollback_fails")
    assert any(
        s["tool"] == "page_oncall" and s["type"] == "action" and s["category"] == "guarded_action" for s in rep.steps
    )


def _run_script(script):  # noqa: ANN001, ANN202
    """Run a script through the real loop, quietly."""
    return Agent(World(scenarios()["clean"]), ScriptedLLM(script), out=lambda s: None).run(), None, None


def test_model_cannot_set_type_or_category() -> None:
    """AC-TS1.5: type and category in the model's call args are ignored, only the harness sets them."""
    script = [call("get_runbook", issue_type="bad_deploy", type="guard_decision", category="failsafe")] * 3
    rep, _, _ = _run_script(script)
    first = [s for s in rep.steps if s["tool"] == "get_runbook" and s["type"] == "action"][0]
    assert first["category"] == "read"
    assert not any(
        s["category"] == "failsafe" and s["type"] == "action" and "get_runbook" in s["text"] for s in rep.steps
    )


def test_log_line_format(run):
    """AC-TS3.1: each line is [step NN] type, category: text; the forced page is [final]."""
    _, _, lines = run("rollback_fails")
    assert all(re.match(r"(\d\d:\d\d:\d\d )?\[(step \d\d|final)\] [a-z ]+, [a-z ]+: ", x) for x in lines)
    assert any(x.split(" ", 1)[-1].startswith("[step 01] reasoning, read: ") for x in lines)
    rep = _run_script([call("get_runbook", issue_type="bad_deploy")] * 5)[0]
    assert rep.steps[-1]["category"] == "failsafe" and rep.steps[-1]["type"] == "action"
    assert any(", guarded action: allowed rollback_deployment" in x for x in lines)
