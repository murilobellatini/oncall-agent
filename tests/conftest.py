"""Shared fixtures. Isolation: no API key and no network in any test (zero cost, enforced)."""

import socket

import pytest

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.sim import scenarios as scenario_module
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    """Remove the real key and block sockets, so a test can never reach a paid API."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    def blocked(*a, **k):
        """Blocked."""
        raise RuntimeError("network is blocked in tests")

    monkeypatch.setattr(socket.socket, "connect", blocked)


@pytest.fixture(autouse=True)
def no_leftover_files():
    """A scenario file registered by one test never shows up in the next."""
    yield
    scenario_module._CUSTOM.clear()


@pytest.fixture
def scenario_file(tmp_path):
    """Write a scenario JSON file into tmp_path and return its path."""
    import json

    def _write(**kw):
        """The file holds name and description plus the given keys."""
        path = tmp_path / "my.json"
        path.write_text(json.dumps({"name": "mine", "description": "my case", **kw}))
        return path

    return _write


@pytest.fixture
def run():
    """Run."""

    def _run(name, script=None, policy=None):
        """Run."""
        world = World(scenarios()[name])
        lines: list[str] = []
        report = Agent(world, ScriptedLLM(script or SCRIPTS[name]), policy, out=lines.append).run()
        return report, world, lines

    return _run
