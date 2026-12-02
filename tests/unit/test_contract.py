"""Tool contract from the assignment PDF + the paging rule (specs/SPEC.md: AC4.1, AC6.1)."""

from incident_agent.safety.guardrails import Guard
from incident_agent.safety.policy import Policy
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World
from incident_agent.tools.action_tools import page_oncall, restart_service, rollback_deployment, scale_out
from incident_agent.tools.read_tools import get_runbook, get_service_dependencies


def world() -> World:
    """World."""
    return World(scenarios()["clean"])


def test_read_tool_return_types():
    """Check that read tool return types."""
    deps = get_service_dependencies(world(), "payment-service")
    assert isinstance(deps, list) and all(isinstance(x, str) for x in deps)
    assert isinstance(get_runbook(world(), "bad_deploy"), str)
    assert isinstance(get_runbook(world(), "nope"), str)


def test_action_tools_return_success_dict_and_page_returns_none():
    """Check that action tools return success dict and page returns none."""
    w = world()
    assert rollback_deployment(w, "fraud-detection-service", "v2.3.0") == {"success": True}
    assert restart_service(w, "checkout-service") == {"success": True}
    assert scale_out(w, "checkout-service", 2) == {"success": True}
    assert page_oncall(w, "platform-oncall", "high", "x") is None and len(w.pages) == 1


def test_early_page_denied_until_a_fix_was_attempted_or_budget_ends():
    """Check that early page denied until a fix was attempted or budget ends."""
    g = Guard(Policy(), world())
    args = {"team": "platform-oncall", "severity": "high"}
    g.step = 3
    assert "attempt a safe fix first" in g.check("page_oncall", args)
    g.step = Policy().max_steps - 1  # last-chance window
    assert g.check("page_oncall", args) is None
    g.step, g.mutations = 3, 1  # a fix was attempted
    assert g.check("page_oncall", args) is None
