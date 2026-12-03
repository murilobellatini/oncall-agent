#!/usr/bin/env python3
"""Print the incident report of the last saved run.

Usage: python scripts/show_report.py [scenario] [--runs-dir DIR]     default: the newest run of any scenario.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from incident_agent.report.render import render  # noqa: E402
from incident_agent.report.schema import IncidentReport  # noqa: E402


def latest(runs: Path, scenario: str) -> Path | None:
    """Return the newest saved run of the scenario (any scenario when empty), or None."""
    name = scenario or "*"
    found = sorted([*runs.glob(f"{name}-*.json"), *runs.glob(f"{name}-*/*.json")], key=lambda p: p.stat().st_mtime)
    return found[-1] if found else None


def main(argv: list[str]) -> int:
    """Render the newest run, or say to run a scenario first."""
    runs = ROOT / "runs"
    if "--runs-dir" in argv:
        i = argv.index("--runs-dir")
        runs, argv = Path(argv[i + 1]), argv[:i] + argv[i + 2 :]
    path = latest(runs, argv[0] if argv else "")
    if path is None:
        print("No saved run yet. Run one first: scripts/dev.sh run clean --offline")
        return 1
    print(f"{path.name}\n")
    print(render(IncidentReport(**json.loads(path.read_text()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
