#!/usr/bin/env python3
"""Benchmark real model runs against the golden runs, by hand only: cents per run, a key from `.env`.

Never under tests, CI, hooks or the deck build. Saved runs are skipped (no model call, no cost); --force redoes them.
Runs go to docs/benchmark/runs/<model>/<case>/<n>.json; then summary.json and docs/benchmark.md are written.

Usage: scripts/dev.sh benchmark [--model M] [--case C | --scenario-file PATH] [--runs N] [--force] [--judge]

A scenario file has no golden: its runs are saved and no score is made until the owner approves a golden.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from regen_samples import load_key  # noqa: E402

from incident_agent.evaluation import config, summary  # noqa: E402
from incident_agent.evaluation.bench import plan, run_all  # noqa: E402
from incident_agent.evaluation.compare import golden_state  # noqa: E402
from incident_agent.evaluation.judge import judge_runs  # noqa: E402
from incident_agent.journey.samples import DEFAULT_MODEL  # noqa: E402
from incident_agent.llm.gemini import GeminiClient, LLMError, env_keys  # noqa: E402
from incident_agent.sim.scenario_file import ScenarioError, use_files  # noqa: E402


def pinned(model: str, key: int) -> GeminiClient:
    """A client that may only use the given model, starting on the key of this run (keys rotate, never printed)."""
    client = GeminiClient(model=model, start_key=key)
    client.chain = [model]
    print(f"  using key {client.key_index + 1}/{len(client.keys)}", flush=True)
    return client


def parse(argv: list[str]) -> dict[str, Any]:
    """The options: models, cases, runs, force, judge."""
    o: dict[str, Any] = {"models": list(config.MODELS), "cases": list(config.CASES), "runs": config.RUNS}
    o |= {"force": "--force" in argv, "judge": "--judge" in argv}
    for flag, key in (("--model", "models"), ("--case", "cases"), ("--runs", "runs")):
        if flag in argv:
            v = argv[argv.index(flag) + 1] if argv.index(flag) + 1 < len(argv) else ""
            o[key] = int(v) if key == "runs" and v.isdigit() else [v] if key != "runs" else 0
    return o


def main(argv: list[str]) -> int:
    """Plan, run, judge when asked, and write the summary and the table."""
    try:
        argv, files = use_files(argv)
    except ScenarioError as e:
        print(e, file=sys.stderr)
        return 2
    o = parse(argv)
    if files:
        o["cases"] = files
    if o["runs"] < 1:
        print("--runs needs a number of 1 or more", file=sys.stderr)
        return 2
    total = len(plan(o["models"], o["cases"], o["runs"]))
    print(f"plan: {len(o['models'])} models x {len(o['cases'])} cases x {o['runs']} runs = {total}")
    load_key(ROOT / ".env")
    if not env_keys():
        print(LLMError("GEMINI_API_KEY is not set (env var or .env file)"), file=sys.stderr)
        return 2
    folder = config.BENCH_DIR
    code = run_all(o["models"], o["cases"], o["runs"], pinned, folder, config.LIVE_DIR, force=o["force"])
    if code == 0 and o["judge"]:
        code = judge_runs(
            o["models"],
            o["cases"],
            o["runs"],
            list(config.MODELS),
            pinned,
            folder,
            lambda c: golden_state(c)[1],
            force=o["force"],
        )
    if code == 0 and not all(golden_state(c)[1] for c in o["cases"]):
        print(
            f"No approved golden for {' '.join(o['cases'])}: runs saved under {folder}, no score. "
            "docs/benchmark.md is kept."
        )
    elif code == 0:
        s = summary.write(folder, sample_model=DEFAULT_MODEL)
        print(f"wrote summary.json and docs/benchmark.md. Recommended model: {s['recommended'] or 'none yet'}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
