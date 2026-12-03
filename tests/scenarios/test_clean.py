"""Scenario clean: investigate, roll back, verify, resolve without paging."""


def test_clean_run_resolves_without_paging(run):
    """Check that clean run resolves without paging."""
    rep, w, lines = run("clean")
    assert rep.status == "RESOLVED" and not rep.escalation["paged"]
    assert rep.actions[0]["action"] == "rollback_deployment" and rep.actions[0]["verified_healthy"] is True
    assert w.is_healthy()
    assert any("reasoning," in x for x in lines) and any("action," in x for x in lines)
