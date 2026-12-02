"""Report validation rejects incomplete model output."""

from incident_agent.report.schema import validate_agent_fields


def test_incomplete_report_rejected():
    """Check that incomplete report rejected."""
    assert validate_agent_fields({"summary": "x"})
