"""Scenario rollback_fails: restart is only a stopgap, so the agent escalates."""


def test_rollback_fails_escalates(run):
    """Check that rollback fails escalates."""
    rep, _, _ = run("rollback_fails")
    assert rep.status == "ESCALATED" and rep.escalation["paged"]
    assert [a["action"] for a in rep.actions][:3] == ["rollback_deployment", "rollback_deployment", "restart_service"]
    assert rep.actions[2]["verified_healthy"] is False
    assert rep.meta["status_overridden"] is False
