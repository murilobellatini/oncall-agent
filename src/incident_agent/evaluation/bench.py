"""The benchmark runner: N saved runs per model and case, skipped when saved, a failure recorded honestly."""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from incident_agent.core.agent import Agent
from incident_agent.evaluation import config
from incident_agent.llm.gemini import LLMError
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

MakeLLM = Callable[[str, int], Any]  # (model, key index) -> a client with .model, pinned to that model


def plan(models: list[str], cases: list[str], runs: int) -> list[tuple[str, str, int]]:
    """Every (model, case, n) of the invocation, model by model."""
    return [(m, c, n) for m in models for c in cases for n in range(1, runs + 1)]


def run_file(folder: Path, model: str, case: str, n: int, kind: str = "json") -> Path:
    """`runs/<model>/<case>/<n>.json`, or `<n>.failed.json`, `<n>.judge.json`."""
    return folder / "runs" / model / case / (f"{n}.{kind}" if kind != "json" else f"{n}.json")


def now() -> str:
    """The time of a run, UTC."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def seed(folder: Path, live: Path, model: str, case: str) -> bool:
    """Copy the valid #111 live run of this model and case in as run 1 (no model call); True when seeded."""
    src = live / model / f"{case}.json"
    if not src.exists():
        return False
    data = json.loads(src.read_text())
    if (data.get("meta") or {}).get("model") != model:
        return False
    data["meta"]["seeded_from"] = f"docs/live-runs/{model}/{case}.json"
    dest = run_file(folder, model, case, 1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(data, indent=2) + "\n")
    return True


def one_run(model: str, case: str, make_llm: MakeLLM, key: int) -> dict[str, Any]:
    """One live run on exactly one model; raises LLMError when it fails or another model answered."""
    t0 = time.monotonic()
    report = Agent(World(scenarios()[case]), make_llm(model, key), out=lambda s: None).run().to_dict()
    answered = report["meta"].get("model")
    if answered != model:
        raise LLMError(f"{answered} answered, not {model}")
    report["meta"]["seconds"] = round(time.monotonic() - t0, 1)
    report["meta"]["ran_at"] = now()
    return report


def _attempt(model: str, case: str, n: int, ctx: dict[str, Any]) -> bool:
    """Skip, seed or run one (model, case, n); True when it failed (the model stops)."""
    folder, say = ctx["folder"], ctx["say"]
    tag, path = f"{model} {case} #{n}", run_file(folder, model, case, n)
    if path.exists() and not ctx["force"]:
        say(f"{tag}: saved, skipped (no model call; --force reruns it)")
        return False
    if n == 1 and not ctx["force"] and seed(folder, ctx["live"], model, case):
        say(f"{tag}: taken from the live run in docs/live-runs (no model call)")
        return False
    ctx["key"] += 1  # the next run starts on the next key
    try:
        report = one_run(model, case, ctx["make_llm"], ctx["key"] - 1)
    except LLMError as e:
        path.parent.mkdir(parents=True, exist_ok=True)
        fail = {"model": model, "case": case, "n": n, "error": str(e), "ran_at": now()}
        run_file(folder, model, case, n, "failed.json").write_text(json.dumps(fail, indent=2) + "\n")
        say(f"{tag}: FAILED, recorded ({str(e)[:90]}); the rest of this model is not started")
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n")
    run_file(folder, model, case, n, "failed.json").unlink(missing_ok=True)
    say(f"{tag}: {report['status']} steps={report['meta'].get('steps')} {report['meta']['seconds']}s saved")
    ctx["sleep"](ctx["pause"])
    return False


def run_all(
    models: list[str],
    cases: list[str],
    runs: int,
    make_llm: MakeLLM,
    folder: Path,
    live: Path,
    say: Callable[[str], None] = print,
    force: bool = False,
    pause: float = 3.0,
    sleep: Callable[[float], None] = time.sleep,
    any_model: bool = False,
) -> int:
    """Run the plan one run at a time; saved runs are skipped; a failure stops that model only. Exit code.

    `any_model` takes a model that is not configured yet (the `add` command): it appears in the slide from its files.
    """
    bad_m = [] if any_model else [m for m in models if m not in config.MODELS]
    bad_c = [c for c in cases if c not in scenarios()]
    if bad_m or bad_c:
        say(f"unknown {'model' if bad_m else 'case'} {(bad_m or bad_c)[0]!r}. Valid models: {' '.join(config.MODELS)}")
        say(f"Valid cases: {' '.join(scenarios())}")
        return 2
    ctx = {"make_llm": make_llm, "folder": folder, "live": live, "say": say, "force": force}
    ctx |= {"pause": pause, "sleep": sleep, "key": 0}
    for model in models:
        _one_model(model, cases, runs, ctx)
    return 0


def _one_model(model: str, cases: list[str], runs: int, ctx: dict[str, Any]) -> None:
    """All runs of one model; after a failure the rest is not started."""
    stopped = False
    for _, case, n in plan([model], cases, runs):
        if stopped:
            ctx["say"](f"{model} {case} #{n}: not started (this model failed earlier, run again later)")
        else:
            stopped = _attempt(model, case, n, ctx)
