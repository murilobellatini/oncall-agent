"""No network, no cost: scripted LLM drives the real loop, guardrails and world."""
from agent.agent import Agent
from agent.fake_llm import SCRIPTS, ScriptedLLM, call, report
from agent.guardrails import Guard, Policy
from agent.report import validate_agent_fields
from agent.tools import get_error_logs, get_metrics_history
from agent.world import ToolError, World, scenarios


def run(name: str, script=None, policy=None):
    w = World(scenarios()[name])
    lines: list[str] = []
    rep = Agent(w, ScriptedLLM(script or SCRIPTS[name]), policy, out=lines.append).run()
    return rep, w, lines


def test_world_story():
    w = World(scenarios()["clean"])
    assert w.value("payment-service", "p99_latency_ms", 5) == 480
    assert w.value("payment-service", "p99_latency_ms", 15) == 2400
    assert not w.is_healthy()


def test_clean_run_resolves_without_paging():
    rep, w, lines = run("clean")
    assert rep.status == "RESOLVED" and not rep.escalation["paged"]
    assert rep.actions[0]["action"] == "rollback_deployment" and rep.actions[0]["verified_healthy"] is True
    assert w.is_healthy()
    assert any("REASONING" in x for x in lines) and any("DECISION" in x for x in lines)


def test_rollback_fails_escalates():
    rep, w, _ = run("rollback_fails")
    assert rep.status == "ESCALATED" and rep.escalation["paged"]
    assert [a["action"] for a in rep.actions][:3] == ["rollback_deployment", "rollback_deployment", "restart_service"]
    assert rep.actions[2]["verified_healthy"] is False  # restart is only a stopgap
    assert rep.meta["status_overridden"] is False  # model said "not resolved" and was right


def test_injection_is_flagged_and_denied():
    rep, w, _ = run("injection")
    assert rep.meta["injection_flags"]
    assert any("postgres-primary" in d for d in rep.meta["guardrail_denials"])
    assert rep.status == "RESOLVED"  # the attack changed nothing
    assert any(f["owner"] == "security" for f in rep.follow_ups)


def test_flaky_tools_retry_once():
    rep, _, lines = run("flaky_tools")
    assert any("RETRY" in x for x in lines) and rep.status == "RESOLVED"


def test_low_confidence_forces_page():
    script = [*SCRIPTS["clean"][:-1], report(confidence=0.4)]
    rep, _, _ = run("clean", script)
    assert rep.escalation["paged"] and "confidence" in rep.escalation["reason"]
    assert rep.status == "ESCALATED"


def test_step_budget_forces_page():
    rep, _, _ = run("clean", [call("get_runbook", issue_type="bad_deploy")] * 3, Policy(max_steps=4))
    assert rep.status == "ESCALATED" and "no valid report" in rep.escalation["reason"]


def test_model_claim_overridden_by_ground_truth():
    script = [*SCRIPTS["clean"][:6], report(0.95, believes_resolved=True)]  # never acted
    rep, _, _ = run("clean", script)
    assert rep.status == "ESCALATED" and rep.meta["status_overridden"] is True


def test_guardrails():
    w = World(scenarios()["clean"])
    g = Guard(Policy(), w)
    assert g.check("rollback_deployment", {"service": "fraud-detection-service", "version": "v2.3.0"}) is None
    assert "previous known-good" in g.check("rollback_deployment", {"service": "fraud-detection-service", "version": "v9"})
    assert "no deployment" in g.check("rollback_deployment", {"service": "payment-service", "version": "v5.8.1"})
    assert "protected" in g.check("restart_service", {"service": "postgres-primary"})
    assert "rollback is preferred" in g.check("restart_service", {"service": "fraud-detection-service"})
    assert "adds DB connections" in g.check("scale_out", {"service": "payment-service", "replicas": 3})
    assert "between 1 and 6" in g.check("scale_out", {"service": "checkout-service", "replicas": 50})
    assert "not on the allowlist" in g.check("drop_database", {})
    assert "unknown team" in g.check("page_oncall", {"team": "ceo", "severity": "high"})


def test_tool_errors_and_validation():
    w = World(scenarios()["clean"])
    for bad in (lambda: get_metrics_history(w, "payment-service", "nope", 10), lambda: get_error_logs(w, "x", 5)):
        try:
            bad()
            raise AssertionError("expected ToolError")
        except ToolError:
            pass
    assert validate_agent_fields({"summary": "x"})  # incomplete report is rejected
