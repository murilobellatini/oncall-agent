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


def latest_report(scenario: str, root: Path = ROOT) -> Path | None:
    """The newest report of a scenario: runs/<scenario>-<time>/report.json, or an older runs/<scenario>-<time>.json."""
    runs = sorted((root / "runs").glob(f"{scenario}-*/report.json")) or sorted(
        (root / "runs").glob(f"{scenario}-*.json")
    )
    return runs[-1] if runs else None


def main(scenario: str, root: Path = ROOT) -> int:
    """Compare the latest report of the scenario with its expected outcome; 0 when it matches."""
    found = latest_report(scenario, root)
    runs = [found] if found else []
    if not runs:
        line = f"| {scenario} | no report (LLM unavailable?) | - | - | - | ❌ |"
        ok = False
    else:
        r = json.loads(runs[0].read_text())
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
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1]))
