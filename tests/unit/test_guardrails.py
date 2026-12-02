"""Each guardrail denies what it should and allows the safe path."""

from incident_agent.safety.guardrails import Guard
from incident_agent.safety.policy import Policy
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World


def test_guardrails():
    """Check that guardrails."""
    w = World(scenarios()["clean"])
    g = Guard(Policy(), w)
    assert g.check("rollback_deployment", {"service": "fraud-detection-service", "version": "v2.3.0"}) is None
    assert "previous known-good" in g.check(
        "rollback_deployment", {"service": "fraud-detection-service", "version": "v9"}
    )
    assert "no deployment" in g.check("rollback_deployment", {"service": "payment-service", "version": "v5.8.1"})
    assert "protected" in g.check("restart_service", {"service": "postgres-primary"})
    assert "rollback is preferred" in g.check("restart_service", {"service": "fraud-detection-service"})
    assert "adds DB connections" in g.check("scale_out", {"service": "payment-service", "replicas": 3})
    assert "between 1 and 6" in g.check("scale_out", {"service": "checkout-service", "replicas": 50})
    assert "not on the allowlist" in g.check("drop_database", {})
    assert "unknown team" in g.check("page_oncall", {"team": "ceo", "severity": "high"})
