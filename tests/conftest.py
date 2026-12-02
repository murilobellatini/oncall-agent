"""Shared fixture: run a scenario through the real loop with a scripted LLM (no network)."""
import pytest

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World


@pytest.fixture
def run():
    def _run(name, script=None, policy=None):
        world = World(scenarios()[name])
        lines: list[str] = []
        report = Agent(world, ScriptedLLM(script or SCRIPTS[name]), policy, out=lines.append).run()
        return report, world, lines
    return _run
