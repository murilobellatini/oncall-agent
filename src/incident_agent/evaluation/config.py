"""The benchmark settings, in one place."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODELS = ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3-flash-preview")
CASES = ("clean", "rollback_fails")
RUNS = 5
MIN_VALID = 3  # valid runs per case before a model can be recommended
STEPS_OVER_GOLDEN = 2
MAX_TOKENS = 40_000
MAX_SECONDS = 120
GOLDEN_DIR = ROOT / "docs" / "golden"
BENCH_DIR = ROOT / "docs" / "benchmark"
LIVE_DIR = ROOT / "docs" / "live-runs"
RUBRIC = BENCH_DIR / "judge-rubric.md"
OFFLINE = "offline-script"  # the scripted model of `add` without --live: free, shown in the slide, never recommended


def known_models(folder: Path | None = None) -> tuple[str, ...]:
    """The configured models, then any other real model that has saved runs (found from the files, no code edit)."""
    base = (folder or BENCH_DIR) / "runs"
    skip = {*MODELS, OFFLINE}
    extra = sorted(p.name for p in base.glob("*") if p.is_dir() and p.name not in skip) if base.exists() else []
    return (*MODELS, *extra)


def known_cases(folder: Path | None = None) -> tuple[str, ...]:
    """The configured cases, then any other case that has saved runs."""
    base = (folder or BENCH_DIR) / "runs"
    found = {p.name for p in base.glob("*/*") if p.is_dir()} if base.exists() else set()
    return (*CASES, *sorted(found - set(CASES)))
