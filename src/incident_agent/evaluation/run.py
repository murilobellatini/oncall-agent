"""Run the benchmark plan and, when asked, judge the saved runs: the one place both `benchmark` and `add` call."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from incident_agent.evaluation import config
from incident_agent.evaluation.bench import MakeLLM, run_all
from incident_agent.evaluation.compare import golden_state
from incident_agent.evaluation.judge import judge_runs


def run_and_judge(
    models: list[str],
    cases: list[str],
    runs: int,
    make_llm: MakeLLM,
    folder: Path,
    live: Path,
    force: bool = False,
    judge: bool = False,
    say: Callable[[str], None] = print,
    golden_dir: Path | None = None,
    any_model: bool = False,
    pause: float = 3.0,
) -> int:
    """Run the plan (saved runs skipped), then judge when asked and the model call went well; the exit code."""
    code = run_all(models, cases, runs, make_llm, folder, live, say, force=force, pause=pause, any_model=any_model)
    if code == 0 and judge:
        code = judge_runs(
            models,
            cases,
            runs,
            list(config.known_models(folder)),
            make_llm,
            folder,
            lambda c: golden_state(c, golden_dir)[1],
            say,
            force=force,
        )
    return code
