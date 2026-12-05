"""The advisory judge: another model scores a finished run from 1 to 5 on a fixed sheet. It never decides."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from incident_agent.evaluation import config
from incident_agent.evaluation.bench import now, run_file
from incident_agent.llm.gemini import LLMError

SYSTEM = "You are a strict reviewer of incident reports. Follow the scoring sheet. Answer only with JSON."
MakeJudge = Callable[
    [str, int], Any
]  # (judge model, key index) -> a client with .complete(system, prompt, temperature)


def rubric_version(rubric: Path | None = None) -> str:
    """The version line of the scoring sheet (`Version: N`)."""
    m = re.search(r"^Version:\s*(\S+)", (rubric or config.RUBRIC).read_text(), re.M)
    return m.group(1) if m else "0"


def pick_judge(model: str, models: list[str], env: dict[str, str] | None = None) -> str | None:
    """BENCHMARK_JUDGE_MODEL when set and not the judged model, else the first other model of the list; never itself."""
    want = (
        env.get("BENCHMARK_JUDGE_MODEL", "") if env is not None else os.environ.get("BENCHMARK_JUDGE_MODEL", "")
    ).strip()
    if want and want != model:
        return want
    return next((m for m in models if m != model), None)


def prompt(golden: dict[str, Any], run: dict[str, Any], rubric: Path | None = None) -> str:
    """The scoring sheet, the golden run as reference and the run to score."""
    return (
        f"{(rubric or config.RUBRIC).read_text()}\n\n## Golden run (reference)\n{json.dumps(golden, indent=1)}\n\n"
        f"## Run to score\n{json.dumps(run, indent=1)}\n\n"
        'Answer with JSON only: {"score": <1 to 5>, "reason": "<one sentence>"}'
    )


def parse(text: str) -> tuple[int, str] | None:
    """(score, reason) from the judge answer; None when it is not JSON or the score is not 1 to 5."""
    try:
        d = json.loads(text)
        score = int(d["score"])
    except (ValueError, KeyError, TypeError):
        return None
    return (score, str(d.get("reason", ""))) if 1 <= score <= 5 else None


def _judge_one(model: str, judge: str, case: str, n: int, gold: dict[str, Any], ctx: dict[str, Any]) -> bool:
    """Score one saved run; True when the judge failed (stop judging this model)."""
    folder, say = ctx["folder"], ctx["say"]
    src, out = run_file(folder, model, case, n), run_file(folder, model, case, n, "judge.json")
    tag = f"judge {model} {case} #{n}"
    if not src.exists():
        return False
    if out.exists() and not ctx["force"] and json.loads(out.read_text()).get("rubric_version") == ctx["version"]:
        say(f"{tag}: saved, skipped (no judge call)")
        return False
    ctx["key"] += 1
    try:
        client = ctx["make_judge"](judge, ctx["key"] - 1)
        text = client.complete(SYSTEM, prompt(gold, json.loads(src.read_text()), ctx["rubric"]), 0.0)
    except LLMError as e:
        bad = {"model": model, "case": case, "n": n, "judge_model": judge, "error": str(e), "ran_at": now()}
        run_file(folder, model, case, n, "judge.failed.json").write_text(json.dumps(bad, indent=2) + "\n")
        say(f"{tag}: FAILED, recorded ({str(e)[:80]})")
        return True
    got = parse(text)
    if got is None:
        say(f"{tag}: answer not a score from 1 to 5, not saved")
        return False
    ans = {"judge_model": judge, "score": got[0], "reason": got[1], "rubric_version": ctx["version"], "ran_at": now()}
    out.write_text(json.dumps(ans, indent=2) + "\n")
    run_file(folder, model, case, n, "judge.failed.json").unlink(missing_ok=True)
    say(f"{tag}: {got[0]}/5 by {judge}")
    return False


def judge_runs(
    models: list[str],
    cases: list[str],
    runs: int,
    all_models: list[str],
    make_judge: MakeJudge,
    folder: Path,
    golden_for: Callable[[str], dict[str, Any] | None],
    say: Callable[[str], None] = print,
    force: bool = False,
    env: dict[str, str] | None = None,
    rubric: Path | None = None,
) -> int:
    """Score every saved run, skipping saved answers of the current rubric version; 429 recorded. Exit code."""
    ctx = {"make_judge": make_judge, "folder": folder, "say": say, "force": force, "rubric": rubric, "key": 0}
    ctx["version"] = rubric_version(rubric)
    for model in models:
        judge = pick_judge(model, all_models, env)
        if judge is None:
            say(f"no judge for {model}: set BENCHMARK_JUDGE_MODEL to another model")
            return 2
        todo = [(c, n, g) for c in cases if (g := golden_for(c)) for n in range(1, runs + 1)]
        next((1 for case, n, gold in todo if _judge_one(model, judge, case, n, gold, ctx)), None)
    return 0
