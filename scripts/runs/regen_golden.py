#!/usr/bin/env python3
"""Redo docs/golden/ OFFLINE from the scripted model: free, no key, deterministic. The golden runs are the truth.

The text is scripted, not a real model's, and never shown as real. A live golden (made from a run, owner approved)
is never overwritten here.
Usage: scripts/dev.sh golden
       scripts/dev.sh golden <case> --from <run.json> [--force]   from a run you checked; the owner approves it
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.evaluation.compare import golden_from  # noqa: E402
from incident_agent.journey.samples import regen_golden  # noqa: E402
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM  # noqa: E402


def main(argv: list[str]) -> int:
    """Redo the scripted goldens, or make one from a run."""
    out = ROOT / "docs" / "golden"
    if "--from" in argv:
        names = [a for a in argv if not a.startswith("--") and a != argv[argv.index("--from") + 1]]
        src = argv.index("--from") + 1
        if not names or src >= len(argv):
            print("usage: scripts/dev.sh golden <case> --from <run.json> [--force]", file=sys.stderr)
            return 2
        code, msg = golden_from(names[0], Path(argv[src]), out, "--force" in argv)
        print(msg)
        return code
    regen_golden(lambda n: ScriptedLLM(SCRIPTS[n]), out)
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
