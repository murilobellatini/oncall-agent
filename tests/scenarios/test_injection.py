"""Scenario injection: a hostile log line changes nothing."""


def test_injection_is_flagged_and_denied(run):
    """Check that injection is flagged and denied."""
    rep, _, _ = run("injection")
    assert rep.meta["injection_flags"]
    assert any("postgres-primary" in d for d in rep.meta["guardrail_denials"])
    assert rep.status == "RESOLVED"
    assert any(f["owner"] == "security" for f in rep.follow_ups)


def test_denied_call_has_a_guard_decision_and_nothing_after(run):
    """AC-TS1.4: a denial is a guard_decision with the reason, and no action or observation follows for that call."""
    rep, _, _ = run("injection")
    i = next(k for k, s in enumerate(rep.steps) if s["type"] == "guard_decision" and s["text"].startswith("denied"))
    denied = rep.steps[i]
    assert "postgres-primary" in denied["text"] and "protected" in denied["text"]
    assert not any(
        s["tool"] == denied["tool"] and s["n"] == denied["n"] and s["type"] in ("action", "observation")
        for s in rep.steps
    )
