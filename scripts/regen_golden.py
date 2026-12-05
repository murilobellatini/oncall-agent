#!/usr/bin/env python3
"""Redo docs/golden/ OFFLINE from the scripted model: free, no key, deterministic. The golden runs are the truth.

The text is scripted, not a real model's, and never shown as real. Usage: scripts/dev.sh golden
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.journey.samples import regen_golden  # noqa: E402
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM  # noqa: E402

if __name__ == "__main__":
    regen_golden(lambda n: ScriptedLLM(SCRIPTS[n]), ROOT / "docs" / "golden")
