"""Saved runs per case: golden (scripted, the truth) and live (one real model each), as JSON and a step log."""

from __future__ import annotations

import json
import os
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

from incident_agent.core.agent import Agent
from incident_agent.evaluation.compare import golden_state
from incident_agent.llm.gemini import LLMError
from incident_agent.report.render import render
from incident_agent.report.schema import IncidentReport
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

SAMPLE_CASES = ("clean", "rollback_fails", "injection", "flaky_tools")
MODELS = ("gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
# The model whose live runs are also docs/sample-runs, which the deck and the journey pages read: one setting to switch.
# gemini-3.5-flash-lite until the quota of gemini-3.5-flash allows its runs (then GEMINI_SAMPLE_MODEL or this default).
DEFAULT_MODEL = os.environ.get("GEMINI_SAMPLE_MODEL") or "gemini-3.5-flash-lite"


def save_sample(name: str, llm: Any, out_dir: Path, label: str | None = None) -> IncidentReport:
    """Run one scenario with the given client and write `<name>.json` and `<name>.txt` in the folder."""
    agent = Agent(World(scenarios()[name]), llm, out=lambda s: None)
    report = agent.run()
    # the step lines without the wall-clock prefix of the live log: a sample must not depend on the day it ran
    head = f"scenario={name} llm={label or getattr(llm, 'model', 'unknown')}"
    lines = [head, "", *(s.line() for s in agent.step_log), "", render(report), ""]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.json").write_text(json.dumps(report.to_dict(), indent=2) + "\n")
    (out_dir / f"{name}.txt").write_text("\n".join(lines))
    return report


def is_saved(name: str, out_dir: Path) -> bool:
    """True when both the json and the log of a case are already saved."""
    return (out_dir / f"{name}.json").exists() and (out_dir / f"{name}.txt").exists()


def regen_golden(make_llm: Callable[[str], Any], out_dir: Path) -> None:
    """Redo every golden run offline from the script of its case; the log says golden and scripted."""
    for name in SAMPLE_CASES:
        if golden_state(name, out_dir)[0] in ("live", "unapproved"):
            continue  # a golden made from a live run is never overwritten by the scripted redo
        save_sample(name, make_llm(name), out_dir, label="OFFLINE-SCRIPT (golden, scripted, not a real model)")


def record_failure(name: str, model: str, error: str, out_dir: Path) -> None:
    """Save why a pinned model gave no run: `<name>.failed.json`, so the gap is visible and never filled by another."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.failed.json").write_text(
        json.dumps({"case": name, "model": model, "error": error}, indent=2) + "\n"
    )


def run_pinned(name: str, model: str, make_llm: Callable[[str], Any], out_dir: Path) -> IncidentReport:
    """One live run on exactly one model; raises LLMError when it fails or another model answered."""
    report = save_sample(name, make_llm(model), out_dir)
    answered = report.meta.get("model")
    if answered != model:
        for ext in ("json", "txt"):
            (out_dir / f"{name}.{ext}").unlink(missing_ok=True)
        raise LLMError(f"{answered} answered, not {model}")
    return report


def regen_live(
    names: list[str],
    models: list[str],
    make_llm: Callable[[str], Any],
    docs: Path,
    say: Callable[[str], None] = print,
    force: bool = False,
) -> int:
    """Redo live runs one at a time under `docs/live-runs/<model>/`, skipping saved ones unless forced; exit code."""
    bad = [n for n in names if n not in scenarios()]
    if bad:
        say(f"unknown case {bad[0]!r}. Valid: {' '.join(scenarios())}")
        return 2
    for model in models:
        for name in names:
            _one(name, model, make_llm, docs, say, force)
    return 0


def _one(
    name: str, model: str, make_llm: Callable[[str], Any], docs: Path, say: Callable[[str], None], force: bool
) -> None:
    """Handle one model and case: skip, run, record a failure, and feed docs/sample-runs for the default model."""
    out = docs / "live-runs" / model
    tag = f"{model} {name}"
    if not force and is_saved(name, out):
        say(f"{tag}: saved result found, skipped (no model call; --force reruns it)")
        return
    (out / f"{name}.failed.json").unlink(missing_ok=True)
    try:
        r = run_pinned(name, model, make_llm, out)
    except LLMError as e:
        record_failure(name, model, str(e), out)
        say(f"{tag}: FAILED, no run saved ({e})")
        return
    say(f"{tag}: {r.status} {r.severity} steps={r.meta.get('steps')}")
    if model == DEFAULT_MODEL and name in SAMPLE_CASES:  # a scenario file is not a published sample
        for ext in ("json", "txt"):
            (docs / "sample-runs").mkdir(exist_ok=True)
            shutil.copyfile(out / f"{name}.{ext}", docs / "sample-runs" / f"{name}.{ext}")
