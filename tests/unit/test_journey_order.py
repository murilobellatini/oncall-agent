"""Harness timestamps and order of steps (AC-JO1 to AC-JO4)."""

import re

from incident_agent.journey.checks import order_problems


def test_every_step_has_a_harness_timestamp(run):
    """AC-JO1: reasoning, action, observation and guard decision all carry `at`, UTC, to the second."""
    for name in ("clean", "rollback_fails", "injection", "flaky_tools"):
        rep, _, _ = run(name)
        assert rep.steps
        assert {s["type"] for s in rep.steps} >= {"reasoning", "action", "observation"}
        for s in rep.steps:
            assert re.fullmatch(r"\d\d:\d\d:\d\d", s["at"]), (name, s)


def test_the_model_cannot_set_a_timestamp(run):
    """AC-JO1: an `at` argument from the model is not used (it is not even a parameter)."""
    from incident_agent.llm.scripted import SCRIPTS, call

    script = [call("get_recent_deployments", since_minutes=60, at="01:00:00"), *SCRIPTS["clean"][1:]]
    rep, _, _ = run("clean", script)
    assert rep.steps[0]["at"] != "01:00:00"


def test_order_holds_on_every_case(run):
    """AC-JO2, AC-JO3: times never go backwards, every action has reasoning before it, every observation an action."""
    for name in ("clean", "rollback_fails", "injection", "flaky_tools"):
        rep, _, _ = run(name)
        assert order_problems(rep) == [], name


def test_backwards_time_fails():
    """AC-JO3: failure path, timestamps going backwards."""
    steps = [
        {"n": 1, "type": "reasoning", "category": "read", "tool": None, "text": "t", "at": "03:16:05"},
        {"n": 1, "type": "action", "category": "read", "tool": "x", "text": "x()", "at": "03:16:01"},
    ]
    assert any("backwards" in p for p in order_problems(_rep(steps)))


def test_action_without_reasoning_fails():
    """AC-JO3: an action with no reasoning before it, and an observation with no action before it."""
    steps = [{"n": 1, "type": "action", "category": "read", "tool": "x", "text": "x()", "at": "03:16:01"}]
    assert any("no reasoning" in p for p in order_problems(_rep(steps)))
    steps = [{"n": 1, "type": "observation", "category": "read", "tool": "x", "text": "r", "at": "03:16:01"}]
    assert any("no action" in p for p in order_problems(_rep(steps)))


def _rep(steps):  # noqa: ANN001, ANN202
    """A minimal report holding only steps."""
    from incident_agent.report.schema import IncidentReport

    return IncidentReport("I", "ESCALATED", "s", {}, [], [], [], [], [], [], {}, steps=steps)
