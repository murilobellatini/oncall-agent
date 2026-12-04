"""Schema 3 and the harness clamp rules (AC-JS1 to AC-JS4)."""

import json
from pathlib import Path

from incident_agent.llm.scripted import SCRIPTS
from incident_agent.llm.scripted import report as scripted_report
from incident_agent.report.schema import IncidentReport
from incident_agent.safety.severity import clamp_severity

CASES = ("clean", "rollback_fails", "injection", "flaky_tools")


def test_report_holds_schema_3_fields(run):
    """AC-JS1: every saved report is schema 3 and holds the five new fields."""
    for name in CASES:
        rep, _, _ = run(name)
        d = json.loads(json.dumps(rep.to_dict()))
        assert d["meta"]["schema_version"] == 3, name
        for key in ("severity", "do_now", "why_human", "next_update", "blocker"):
            assert key in d, (name, key)
        assert d["severity"] in ("Low", "Medium", "High", "Critical")


def _with(script, **changes):  # noqa: ANN001, ANN202
    """Copy a script and change the arguments of its submit_report call."""
    out = [dict(c, args=dict(c["args"])) for c in script]
    out[-1]["args"].update(changes)
    return out


def test_harness_raises_low_for_an_escalated_run(run):
    """AC-JS2: the model proposes Low, the run is escalated, so the harness raises it to High or more."""
    rep, _, _ = run("rollback_fails", _with(SCRIPTS["rollback_fails"], severity="Low"))
    assert rep.status == "ESCALATED" and rep.severity in ("High", "Critical")


def test_harness_lowers_critical_for_a_resolved_run(run):
    """AC-JS2: Critical proposed for a resolved run becomes Medium."""
    rep, _, _ = run("clean", _with(SCRIPTS["clean"], severity="Critical"))
    assert rep.status == "RESOLVED" and rep.severity == "Medium"


def test_clamp_rules_directly():
    """AC-JS2: the pure rule, every corner."""
    assert clamp_severity("Low", "ESCALATED", critical_ok=False) == "High"
    assert clamp_severity("Critical", "ESCALATED", critical_ok=False) == "High"
    assert clamp_severity("Critical", "ESCALATED", critical_ok=True) == "Critical"
    assert clamp_severity("Critical", "RESOLVED", critical_ok=True) == "Medium"
    assert clamp_severity("High", "RESOLVED", critical_ok=False) == "Medium"
    assert clamp_severity("nonsense", "RESOLVED", critical_ok=False) == "Low"
    assert clamp_severity("", "ESCALATED", critical_ok=True) == "Critical"


def test_old_report_loads_and_renders_without_new_fields():
    """AC-JS3: a schema 2 report loads with the new fields empty (the page omitting them: test_journey_templates)."""
    old = json.loads((Path(__file__).parents[1] / "fixtures" / "report_schema2.json").read_text())
    rep = IncidentReport.from_dict(old)
    assert rep.severity == "" and rep.do_now == "" and rep.next_update == "" and rep.blocker == ""


def test_blocker_names_the_last_failed_action_and_tool(run):
    """AC-JS4: a failed action gives the blocker; no failed action gives an empty one."""
    rep, _, _ = run("rollback_fails")
    assert "rollback_deployment" in rep.blocker and "lock" in rep.blocker
    rep, _, _ = run("clean")
    assert rep.blocker == ""


def test_next_update_only_when_paged(run):
    """Contract: detection plus 30 minutes when paged, none when resolved."""
    assert run("rollback_fails")[0].next_update == "03:44"
    assert run("clean")[0].next_update == ""


def test_do_now_falls_back_to_first_p1_follow_up(run):
    """Contract: an empty do_now is filled from the first P1 follow-up."""
    rep, _, _ = run("rollback_fails", _with(SCRIPTS["rollback_fails"], do_now=""))
    assert rep.do_now == scripted_report()["args"]["follow_ups"][0]["item"]
