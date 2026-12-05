"""A custom scenario file runs offline with the generic script (AC-SF6)."""

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import ScriptedLLM, script_for
from incident_agent.sim.scenario_file import load_file
from incident_agent.sim.world import World


def play(scenario_file, **kw):
    """Run a file offline and return the report."""
    sc = load_file(scenario_file(**kw))
    return Agent(World(sc), ScriptedLLM(script_for(sc.name, sc.rollback_fails, sc)), out=lambda s: None).run()


def test_plain_file_resolves_with_the_culprit_rolled_back(scenario_file) -> None:
    """AC-SF6: RESOLVED, rollback to the previous version of the culprit, the culprit in the report."""
    rep = play(scenario_file, deploy={"service": "payment-service", "version": "v5.9.0", "previous_version": "v5.8.2"})
    assert rep.status == "RESOLVED" and rep.root_cause["culprit_service"] == "payment-service"
    assert rep.root_cause["version"] == "v5.9.0"
    assert rep.actions[0]["action"] == "rollback_deployment" and "v5.8.2" in str(rep.actions[0]["args"])


def test_blocked_file_escalates_with_a_page(scenario_file) -> None:
    """AC-SF6: rollback twice, restart, page, ESCALATED."""
    rep = play(scenario_file, rollback_blocked=True, timeouts={"get_error_logs": 1})
    assert rep.status == "ESCALATED" and rep.escalation["paged"]
    assert [a["action"] for a in rep.actions][-2:] == ["restart_service", "page_oncall"]


def test_a_file_with_a_default_name_gets_its_own_script(scenario_file) -> None:
    """AC-SF6: the default names keep their scripts; a different file of that name plays the generic one."""
    rep = play(scenario_file, name="clean", deploy={"service": "payment-service"})
    assert rep.root_cause["culprit_service"] == "payment-service"
