"""The cases of the journey: the committed sample runs and every scenario in the code."""

from __future__ import annotations

import json
import os
from pathlib import Path

from incident_agent.core.agent import Agent
from incident_agent.journey.build import Journey, build_case
from incident_agent.llm.scripted import ScriptedLLM, script_for
from incident_agent.report.schema import IncidentReport
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

ROOT = Path(__file__).resolve().parents[3]
SAMPLES = ROOT / "docs" / "sample-runs"
FREE_KEY = "https://aistudio.google.com/apikey"


def case_names() -> list[str]:
    """Every case: scenarios of the code and committed samples, sorted, without repeats."""
    samples = {p.stem for p in SAMPLES.glob("*.json")}
    return sorted(samples | set(scenarios()))


def sample(name: str) -> IncidentReport | None:
    """The committed sample run of a case, if there is one."""
    path = SAMPLES / f"{name}.json"
    return IncidentReport.from_dict(json.loads(path.read_text())) if path.exists() else None


def run_scripted(name: str) -> IncidentReport:
    """Run a scenario offline with its script: free, no key."""
    sc = scenarios()[name]
    llm = ScriptedLLM(script_for(name, sc.rollback_fails, sc))
    return Agent(World(sc), llm, out=lambda s: None).run()


def run_live(name: str, key: str) -> IncidentReport:
    """Run a scenario with the real model; the caller checked that a key exists."""
    from incident_agent.llm.gemini import GeminiClient

    os.environ.setdefault("GEMINI_API_KEY", key)
    return Agent(World(scenarios()[name]), GeminiClient(), out=lambda s: None).run()


def report_for(name: str, live: bool = False, key: str = "", scripted: bool = False) -> IncidentReport:
    """The report of a case: a live run when asked, a fresh scripted run when `scripted`, else the committed sample."""
    if live:
        return run_live(name, key)
    if scripted and name in scenarios():
        return run_scripted(name)
    return sample(name) or run_scripted(name)


def build_all(offline: bool = True) -> dict[str, Journey]:
    """Render the journey of every case (committed sample, else scripted run)."""
    _ = offline
    return {name: build_case(report_for(name), name) for name in case_names()}
