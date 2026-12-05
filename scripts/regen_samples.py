#!/usr/bin/env python3
"""Live runs on the real Gemini model, one model and case at a time, saved under docs/live-runs/<model>/.

By hand only: a few cents per run, key from `.env`, never under tests, CI or the deck build. A saved run is skipped
(no model call, no cost); --force reruns it. The default model's runs are also copied to docs/sample-runs/, which the
deck and the journey pages read. Each run is pinned to its model; a model with no answer is recorded as failed.

Usage: python scripts/regen_samples.py [--model M | --all] [--force] [case ...]   (or: scripts/dev.sh samples ...)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.journey.samples import DEFAULT_MODEL, MODELS, SAMPLE_CASES, regen_live  # noqa: E402
from incident_agent.llm.gemini import GeminiClient, LLMError  # noqa: E402


def load_key(path: Path) -> None:
    """Put GEMINI_API_KEY from `.env` into the environment unless it is set already; never print it."""
    if os.environ.get("GEMINI_API_KEY") or not path.exists():
        return
    for line in path.read_text().splitlines():
        if line.startswith("GEMINI_API_KEY="):
            os.environ["GEMINI_API_KEY"] = line.split("=", 1)[1].strip().strip("'\"")


def pinned(model: str) -> GeminiClient:
    """A client that may only use the given model: no fallback to another one."""
    client = GeminiClient(model=model)
    client.chain = [model]
    return client


def parse(argv: list[str]) -> tuple[list[str], list[str], bool]:
    """Split the arguments into models, cases and the force flag."""
    force = "--force" in argv
    models = list(MODELS) if "--all" in argv else [DEFAULT_MODEL]
    args = [a for a in argv if a not in ("--force", "--all")]
    if "--model" in args:
        i = args.index("--model")
        models = [args[i + 1]] if i + 1 < len(args) else []
        del args[i : i + 2]
    return models, args or list(SAMPLE_CASES), force


def main(argv: list[str]) -> int:
    """Run the chosen models and cases (default model, four cases) and save them."""
    models, names, force = parse(argv)
    if not models:
        print("--model needs a model name", file=sys.stderr)
        return 2
    load_key(ROOT / ".env")
    try:
        pinned(models[0])
    except LLMError as e:
        print(e, file=sys.stderr)
        return 2
    return regen_live(names, models, pinned, ROOT / "docs", force=force)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
