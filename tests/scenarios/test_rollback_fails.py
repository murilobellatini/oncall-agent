"""Scenario rollback_fails: restart is only a stopgap, so the agent escalates."""


def test_rollback_fails_escalates(run):
    """Check that rollback fails escalates."""
    rep, _, _ = run("rollback_fails")
    assert rep.status == "ESCALATED" and rep.escalation["paged"]
    assert [a["action"] for a in rep.actions][:3] == ["rollback_deployment", "rollback_deployment", "restart_service"]
    assert rep.actions[2]["verified_healthy"] is False
    assert rep.meta["status_overridden"] is False


def test_forced_page_is_a_failsafe_action():
    """AC-TS1.3: when the harness pages on its own, the step is an action of category failsafe, logged as [final]."""
    from incident_agent.core.agent import Agent
    from incident_agent.llm.scripted import ScriptedLLM, call
    from incident_agent.safety.policy import Policy
    from incident_agent.sim.scenarios import scenarios
    from incident_agent.sim.world import World

    lines: list[str] = []
    script = [call("get_runbook", issue_type="bad_deploy")] * 6
    rep = Agent(World(scenarios()["rollback_fails"]), ScriptedLLM(script), Policy(max_steps=4), out=lines.append).run()
    last = rep.steps[-1]
    assert (last["type"], last["category"], last["tool"]) == ("action", "failsafe", "page_oncall")
    assert "harness-forced" in last["text"]
    assert lines[-1].split(" ", 1)[1].startswith("[final] action, failsafe: harness-forced")
