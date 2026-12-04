"""The agentic loop itself: termination, restricted last steps, denials fed back (specs/SPEC.md S8)."""

import json

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM, call
from incident_agent.safety.policy import Policy
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World


class RecordingLLM(ScriptedLLM):
    """Scripted model that records what the loop sends it."""

    def __init__(self, script):
        """Set up the instance."""
        super().__init__(script)
        self.only_seen, self.histories = [], []

    def generate(self, system, history, decls, only=None):
        """Generate."""
        self.only_seen.append(only)
        self.histories.append(json.dumps(history))
        return super().generate(system, history, decls, only)


def run_recorded(name, script, policy=None):
    """Run recorded."""
    llm = RecordingLLM(script)
    report = Agent(World(scenarios()[name]), llm, policy, out=lambda s: None).run()
    return report, llm


def test_loop_stops_at_max_steps():
    """Check that loop stops at max steps."""
    _, llm = run_recorded("clean", [call("get_runbook", issue_type="bad_deploy")] * 20, Policy(max_steps=5))
    assert len(llm.only_seen) == 5


def test_last_two_steps_only_allow_report_or_page():
    """Check that last two steps only allow report or page."""
    _, llm = run_recorded("clean", [call("get_runbook", issue_type="bad_deploy")] * 20, Policy(max_steps=4))
    assert llm.only_seen == [None, None, ["submit_report", "page_oncall"], ["submit_report", "page_oncall"]]


def test_denial_is_fed_back_to_the_model():
    """Check that denial is fed back to the model."""
    _, llm = run_recorded("injection", SCRIPTS["injection"])
    assert "GUARDRAIL_DENIED" in llm.histories[-1]


def test_log_and_report_list_the_same_steps(run):
    """AC-TS3.2: the log lines and report.steps come from the same objects, same order."""
    import re

    for name in ("clean", "rollback_fails", "injection", "flaky_tools"):
        rep, _, lines = run(name)
        parsed = [
            re.match(r"(?:\d\d:\d\d:\d\d )?\[(?:step \d+|final)\] ([a-z ]+), ([a-z ]+): (.*)$", x, re.S) for x in lines
        ]
        assert all(parsed), name
        words = [(m.group(1), m.group(2), m.group(3)) for m in parsed]
        from incident_agent.report.steps import CATEGORIES, TYPES

        saved = [(TYPES[s["type"]], CATEGORIES[s["category"]], s["text"]) for s in rep.steps]
        assert words == saved, name
