"""Scenario flaky_tools: timeouts are retried once."""


def test_flaky_tools_retry_once(run):
    """Check that flaky tools retry once."""
    rep, _, lines = run("flaky_tools")
    assert any("RETRY" in x for x in lines) and rep.status == "RESOLVED"
