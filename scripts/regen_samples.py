#!/usr/bin/env python3
"""Regenerate docs/sample-runs/ OFFLINE from the scripted model: free, no key, deterministic.

The text is scripted, not a real model's. Run it after a schema change, then `scripts/make_deck.py` and
`scripts/make_playground.py` to refresh the decks.

Usage: python scripts/regen_samples.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.core.agent import Agent  # noqa: E402
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM  # noqa: E402
from incident_agent.report.render import render  # noqa: E402
from incident_agent.sim.scenarios import scenarios  # noqa: E402
from incident_agent.sim.world import World  # noqa: E402

OUT = ROOT / "docs" / "sample-runs"


def main() -> None:
    """Run every scenario with its script and write `<name>.json` and `<name>.txt`."""
    for name in sorted(scenarios()):
        agent = Agent(World(scenarios()[name]), ScriptedLLM(SCRIPTS[name]), out=lambda s: None)
        rep = agent.run()
        # the step lines without the wall-clock prefix the live log carries: a sample must not depend on the day it ran
        lines = [f"scenario={name} llm=OFFLINE-SCRIPT", "", *(s.line() for s in agent.step_log), "", render(rep), ""]
        (OUT / f"{name}.json").write_text(json.dumps(rep.to_dict(), indent=2) + "\n")
        (OUT / f"{name}.txt").write_text("\n".join(lines))
        print(f"{name}: {rep.status} {rep.severity}")


if __name__ == "__main__":
    main()
