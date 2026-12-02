"""The harness floors: low confidence, step budget, and a model claim contradicted by metrics."""

from incident_agent.llm.scripted import SCRIPTS, call, report
from incident_agent.safety.policy import Policy


def test_low_confidence_forces_page(run):
    """Check that low confidence forces page."""
    rep, _, _ = run("clean", [*SCRIPTS["clean"][:-1], report(confidence=0.4)])
    assert rep.escalation["paged"] and "confidence" in rep.escalation["reason"]
    assert rep.status == "ESCALATED"


def test_step_budget_forces_page(run):
    """Check that step budget forces page."""
    rep, _, _ = run("clean", [call("get_runbook", issue_type="bad_deploy")] * 3, Policy(max_steps=4))
    assert rep.status == "ESCALATED" and "no valid report" in rep.escalation["reason"]


def test_model_claim_overridden_by_ground_truth(run):
    """Check that model claim overridden by ground truth."""
    rep, _, _ = run("clean", [*SCRIPTS["clean"][:6], report(0.95, believes_resolved=True)])
    assert rep.status == "ESCALATED" and rep.meta["status_overridden"] is True
