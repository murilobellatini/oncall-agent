#!/usr/bin/env python3
"""CLI: python run.py [--scenario clean|rollback_fails|injection|flaky_tools] [--offline]"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

from incident_agent.core.agent import Agent  # noqa: E402
from incident_agent.llm.gemini import GeminiClient, LLMError  # noqa: E402
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM  # noqa: E402
from incident_agent.report.export import save_report  # noqa: E402
from incident_agent.report.render import render  # noqa: E402
from incident_agent.safety.policy import Policy  # noqa: E402
from incident_agent.sim.scenarios import scenarios  # noqa: E402
from incident_agent.sim.world import World  # noqa: E402


def load_dotenv(path: Path) -> None:
    """Tiny .env reader (KEY=VALUE); never overrides real env vars."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


def approver(name: str, args: dict) -> bool:
    return input(f"APPROVE {name}({args})? [y/N] ").strip().lower() == "y"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="clean", choices=sorted(scenarios()))
    ap.add_argument("--offline", action="store_true", help="scripted fake LLM (backup/demo only, NOT a real model)")
    ap.add_argument("--max-steps", type=int, default=12)
    ap.add_argument("--require-approval", nargs="*", default=[], help="tool names needing a human y/N")
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    load_dotenv(ROOT / ".env")
    try:
        llm = ScriptedLLM(SCRIPTS[a.scenario]) if a.offline else GeminiClient(model=a.model)
    except LLMError as e:
        print(e, file=sys.stderr)
        return 2
    policy = Policy(max_steps=a.max_steps, approval_required=frozenset(a.require_approval))
    print(f"scenario={a.scenario} llm={'OFFLINE-SCRIPT' if a.offline else llm.model}\n")
    try:
        report = Agent(World(scenarios()[a.scenario]), llm, policy, approver).run()
    except LLMError as e:
        print(f"LLM unavailable: {e}", file=sys.stderr)
        return 3
    print("\n" + render(report))
    folder = ROOT / "runs" / f"{a.scenario}-{time.strftime('%Y%m%d-%H%M%S')}"
    for path in save_report(report, folder, report.incident_id):
        print(f"saved {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
