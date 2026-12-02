"""Scenario flaky_tools: timeouts are retried once."""


def test_flaky_tools_retry_once(run):
    rep, _, lines = run("flaky_tools")
    assert any("RETRY" in x for x in lines) and rep.status == "RESOLVED"
