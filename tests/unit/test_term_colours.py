"""Run log colours come from the report palette, per step type and outcome (SPEC-v0.47.0 UI8)."""

import re

import pytest

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.report.palette import COLOURS
from incident_agent.report.steps import Step
from incident_agent.report.term import DIM, legend, paint, rgb
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

CASES = [
    (Step(1, "reasoning", "read", "think"), "reasoning"),
    (Step(1, "action", "read", "get_runbook({})"), "action"),
    (Step(1, "observation", "read", "[]"), "observation"),
    (Step(1, "guard_decision", "guarded_action", "allowed rollback"), "guard"),
    (Step(1, "guard_decision", "guarded_action", "denied rollback: lock"), "failure"),
    (Step(1, "observation", "guarded_action", "ERROR boom"), "failure"),
    (Step(1, "observation", "guarded_action", "verify healthy=True {}"), "success"),
]


@pytest.mark.parametrize(("step", "meaning"), CASES)
def test_each_step_type_and_outcome_has_its_palette_colour(monkeypatch, step, meaning):
    """AC-UI8.1: reasoning blue, action violet, observation grey, guard amber, ok green, blocked red."""
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert paint(step, "x") == f"{rgb(meaning)}x\x1b[0m"
    assert COLOURS[meaning].lstrip("#")  # the colour is the report palette's


def test_unverified_failsafe_step_is_dim(monkeypatch):
    """AC-UI8.1: a harness-forced step nobody verified is dim."""
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert paint(Step(2, "action", "failsafe", "page", final=True), "x").startswith(DIM)


def test_no_colour_without_a_terminal_or_with_no_color(monkeypatch):
    """AC-UI8.2: plain when not a tty or NO_COLOR is set; the legend is one line either way."""
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("NO_COLOR", raising=False)
    assert paint(CASES[0][0], "x") == "x"  # pytest output is not a terminal
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("NO_COLOR", "1")
    assert paint(CASES[0][0], "x") == "x" and "\x1b" not in legend()
    assert legend().count("\n") == 0 and "blocked" in legend() and "unverified" in legend()


def test_run_lines_are_coloured_when_forced(monkeypatch):
    """AC-UI8.3: a forced-colour run paints its step lines, after the time prefix; the legend names the colours."""
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    lines: list[str] = []
    Agent(World(scenarios()["clean"]), ScriptedLLM(SCRIPTS["clean"]), out=lines.append).run()
    assert all(re.match(r"\d\d:\d\d:\d\d \x1b\[", ln) for ln in lines)
    assert "\x1b[0m" in lines[0] and "\x1b[38;2;" in legend()
