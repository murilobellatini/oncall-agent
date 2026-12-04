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


def test_page_sorts_steps_by_time_and_keeps_the_order_inside_a_step():
    """AC-JO2: steps by `at`; inside a step reasoning, then action, then observation."""
    from incident_agent.journey.facts import event_rows

    from .journey_cases import all_reports

    rank = {"reasoning": 0, "action": 2, "observation": 3}
    for name, rep in all_reports().items():
        rep.steps = list(reversed(rep.steps))
        rows = event_rows(rep)
        firsts = [r["events"][0]["at"] for r in rows]
        assert firsts == sorted(firsts), name
        for row in rows:
            order = [rank[e["type"]] for e in row["events"] if e["type"] in rank]
            assert order == sorted(order), (name, row["n"])


def test_report_and_issue_show_the_same_order_and_offsets():
    """AC-JO4: the offsets in the report page equal the offsets in the issue, in the same order."""
    from incident_agent.journey.build import build_case

    from .journey_cases import all_reports

    ts = re.compile(r'class="ts"[^>]*>([^<]*)<')
    for name, rep in all_reports().items():
        files = build_case(rep).files
        assert ts.findall(files["report.html"]) == ts.findall(files["issue.html"]) != [], name
