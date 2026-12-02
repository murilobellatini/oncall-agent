"""World simulation: the incident has the expected shape."""

from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World


def test_world_story():
    """Check that world story."""
    w = World(scenarios()["clean"])
    assert w.value("payment-service", "p99_latency_ms", 5) == 480
    assert w.value("payment-service", "p99_latency_ms", 15) == 2400
    assert not w.is_healthy()
