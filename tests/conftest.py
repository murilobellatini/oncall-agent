"""Shared fixtures. Isolation: no API key and no network in any test (zero cost, enforced)."""

import os
import socket

import pytest

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.sim import scenarios as scenario_module
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

NO_NETWORK = (
    "tests never reach the network or a model (no cost): use ScriptedLLM, the offline script; "
    "the real model runs only in the nightly workflow"
)
LOOPBACK = ("127.0.0.1", "::1", "localhost")


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    """Remove every real key and block anything but this machine, so a test never costs money."""
    for name in [n for n in os.environ if n.startswith("GEMINI_API_KEY")]:
        monkeypatch.delenv(name, raising=False)
    real_connect, real_lookup = socket.socket.connect, socket.getaddrinfo

    def connect(self, address, *a, **k):
        """Allow this machine (browser tests) and unix sockets; refuse everything else with a clear message."""
        host = address[0] if isinstance(address, tuple) else None
        if host is not None and host not in LOOPBACK:
            raise RuntimeError(f"network is blocked in tests: {host}. {NO_NETWORK}")
        return real_connect(self, address, *a, **k)

    def lookup(host, *a, **k):
        """Refuse a name lookup of any host that is not this machine."""
        if host not in LOOPBACK and host is not None:
            raise RuntimeError(f"network is blocked in tests: {host}. {NO_NETWORK}")
        return real_lookup(host, *a, **k)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "getaddrinfo", lookup)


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
