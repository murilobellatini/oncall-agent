"""Single agent by decision: nine tools plus submit_report, none spawns agents (specs/SPEC.md S9)."""

from incident_agent.report.schema import SUBMIT_REPORT_SPEC
from incident_agent.tools.registry import TOOLS, declarations

NINE = {
    "get_service_dependencies",
    "get_recent_deployments",
    "get_error_logs",
    "get_metrics_history",
    "get_runbook",
    "rollback_deployment",
    "restart_service",
    "scale_out",
    "page_oncall",
}


def test_allowlist_is_exactly_the_nine_tools():
    """Check that allowlist is exactly the nine tools."""
    assert set(TOOLS) == NINE


def test_model_sees_nine_tools_plus_submit_report():
    """Check that model sees nine tools plus submit report."""
    names = {d["name"] for d in declarations([SUBMIT_REPORT_SPEC])}
    assert names == NINE | {"submit_report"}
