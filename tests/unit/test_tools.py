"""Tools fail loudly on bad input."""

import pytest

from incident_agent.sim.errors import ToolError
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World
from incident_agent.tools.read_tools import get_error_logs, get_metrics_history


def test_tool_errors():
    """Check that tool errors."""
    w = World(scenarios()["clean"])
    with pytest.raises(ToolError):
        get_metrics_history(w, "payment-service", "nope", 10)
    with pytest.raises(ToolError):
        get_error_logs(w, "x", 5)
