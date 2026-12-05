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
