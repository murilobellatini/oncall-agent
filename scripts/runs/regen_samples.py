#!/usr/bin/env python3
"""Live runs on the real Gemini model, one model and case at a time, saved under docs/live-runs/<model>/.

By hand only: a few cents per run, key from `.env`, never under tests, CI or the deck build. A saved run is skipped
(no model call, no cost); --force reruns it. The default model's runs are also copied to docs/sample-runs/, which the
deck and the journey pages read. Each run is pinned to its model; a model with no answer is recorded as failed.

Usage: python scripts/runs/regen_samples.py [--model M | --all] [--force] [--scenario-file PATH] [case ...]
(or: scripts/dev.sh samples ...)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.journey.samples import DEFAULT_MODEL, MODELS, SAMPLE_CASES, regen_live  # noqa: E402
from incident_agent.llm.gemini import GeminiClient, LLMError, env_keys  # noqa: E402
from incident_agent.sim.scenario_file import ScenarioError, use_files  # noqa: E402

_RUNS = [0]  # runs so far: the client of each run starts on the next key


def load_key(path: Path) -> None:
    """Put GEMINI_API_KEY, GEMINI_API_KEY_2 and so on from `.env` into the environment unless set; never print them."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        name, _, value = line.partition("=")
        if name.startswith("GEMINI_API_KEY") and name not in os.environ:
            os.environ[name] = value.strip().strip("'\"")


def pinned(model: str) -> GeminiClient:
    """A client that may only use the given model: no fallback to another one."""
    client = GeminiClient(model=model, start_key=_RUNS[0])
    _RUNS[0] += 1
    client.chain = [model]
    print(f"  using key {client.key_index + 1}/{len(client.keys)}", flush=True)
    return client


def parse(argv: list[str], default: tuple[str, ...] = SAMPLE_CASES) -> tuple[list[str], list[str], bool]:
    """Split the arguments into models, cases (the default ones when none is named) and the force flag."""
    force = "--force" in argv
    models = list(MODELS) if "--all" in argv else [DEFAULT_MODEL]
    args = [a for a in argv if a not in ("--force", "--all")]
    if "--model" in args:
        i = args.index("--model")
        models = [args[i + 1]] if i + 1 < len(args) else []
        del args[i : i + 2]
    return models, args or list(default), force


def main(argv: list[str]) -> int:
    """Run the chosen models and cases (default model, four cases) and save them."""
    try:
        argv, files = use_files(argv)
    except ScenarioError as e:
        print(e, file=sys.stderr)
        return 2
    models, names, force = parse(argv, tuple(files) or SAMPLE_CASES)
    if not models:
        print("--model needs a model name", file=sys.stderr)
        return 2
    load_key(ROOT / ".env")
    if not env_keys():
        print(LLMError("GEMINI_API_KEY is not set (env var or .env file)"), file=sys.stderr)
        return 2
    return regen_live(names, models, pinned, ROOT / "docs", force=force)


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
