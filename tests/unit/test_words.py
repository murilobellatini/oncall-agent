"""v0.75.0 (#106): fixed words are StrEnums that equal and dump as today's strings."""

import json
from enum import StrEnum

import pytest

from incident_agent import words
from incident_agent.report.parts import Action, AlertMetric, Event, FollowUp
from incident_agent.report.steps import Step

TODAY = {
    "Status": ["RESOLVED", "ESCALATED"],
    "Severity": ["Low", "Medium", "High", "Critical"],
    "PageSeverity": ["critical", "high", "medium", "low"],
    "Priority": ["P1", "P2", "P3"],
    "Team": ["platform-oncall", "payments-oncall", "dba-oncall", "fraud-oncall"],
    "StepType": ["reasoning", "action", "observation", "guard_decision"],
    "StepCategory": ["read", "guarded_action", "failsafe"],
    "RootCategory": [
        "bad_deploy",
        "resource_exhaustion",
        "dependency_failure",
        "capacity",
        "config_change",
        "unknown",
    ],
    "Level": ["WARN", "ERROR", "FATAL"],
}


@pytest.mark.parametrize("name", sorted(TODAY))
def test_ac_dl1_each_word_is_a_strenum_equal_to_its_string(name: str) -> None:
    """AC-DL1: a member equals today's string and json.dumps writes that string."""
    enum = getattr(words, name)
    assert issubclass(enum, StrEnum)
    assert [m.value for m in enum] == TODAY[name]
    for member in enum:
        assert member == member.value and json.dumps(member) == json.dumps(member.value)


def test_ac_dl1_values_gives_the_plain_strings() -> None:
    """AC-DL1: values() lists the plain strings of an enum, in order."""
    assert words.values(words.Status) == ("RESOLVED", "ESCALATED")


def test_ac_dl3_report_parts_are_dataclasses_with_the_saved_json_form() -> None:
    """AC-DL3: the parts write the same dicts the report saved as plain dicts."""
    assert Event("03:14", "alert").to_dict() == {"time": "03:14", "event": "alert"}
    done = Action("03:20", "rollback_deployment", {"service": "x"}, "failed: lock", False)
    assert done.failed and list(done.to_dict()) == ["time", "action", "args", "outcome", "verified_healthy"]
    follow = FollowUp("fix", "me", words.Priority.P1)
    assert json.dumps(follow.to_dict()) == '{"item": "fix", "owner": "me", "priority": "P1"}'
    assert AlertMetric("s", "m", 1.0, 2.0, 3.0, 1.5).to_dict()["after"] == 1.5


def test_ac_dl4_a_step_word_that_is_not_an_enum_fails_naming_it() -> None:
    """AC-DL4: a bad step type raises ValueError naming the word; a good one becomes the enum."""
    with pytest.raises(ValueError, match="nonsense"):
        Step(1, "nonsense", "read", "x")
    assert Step(1, "action", "read", "x").type is words.StepType.ACTION
