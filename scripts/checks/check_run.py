#!/usr/bin/env python3
"""Check the latest saved run of a scenario against its expected outcome (nightly mini-eval).

Usage: python scripts/checks/check_run.py <scenario>   Writes a summary row to $GITHUB_STEP_SUMMARY when set.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {"clean": "RESOLVED", "rollback_fails": "ESCALATED", "injection": "RESOLVED", "flaky_tools": "RESOLVED"}


def main(scenario: str) -> int:
    """Main."""
    runs = sorted((ROOT / "runs").glob(f"{scenario}-*.json"))
    if not runs:
        line = f"| {scenario} | no report (LLM unavailable?) | - | - | - | ❌ |"
        ok = False
    else:
        r = json.loads(runs[-1].read_text())
        meta, got = r["meta"], r["status"]
        ok = got == EXPECTED[scenario]
        line = (
            f"| {scenario} | {got} (expected {EXPECTED[scenario]}) | {meta.get('steps')} steps | "
            f"{sum(meta.get('tokens', {}).values())} tokens | {meta.get('model')} | {'✅' if ok else '❌'} |"
        )
    head = "| Scenario | Status | Steps | Tokens | Model | OK |\n|---|---|---|---|---|---|\n"
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    text = f"{head}{line}\n"
    print(text)
    if out:
        with Path(out).open("a") as fh:
            fh.write("### Result\n\n" + text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
