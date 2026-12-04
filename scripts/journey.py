#!/usr/bin/env python3
"""Render the incident journey of every case. `scripts/dev.sh journey --help` explains it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from incident_agent.journey.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
