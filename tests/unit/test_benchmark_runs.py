"""The benchmark runner: plan, save, skip, seed, 429, and nothing in tests or CI (SPEC-v0.67.0 BM2)."""

import json
import re
from pathlib import Path
from typing import Any

from incident_agent.evaluation import config
from incident_agent.evaluation.bench import plan, run_all
from incident_agent.llm.gemini import LLMError
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM

ROOT = Path(__file__).resolve().parents[2]
M = "gemini-3.5-flash-lite"


class Fake(ScriptedLLM):
    """A scripted client with a Gemini model name."""

    def __init__(self, case: str, model: str) -> None:
        """Script the case."""
        super().__init__(SCRIPTS[case])
        self.model = model


class Factory:
    """Makes a fake client per run, records model and key, and raises a 429 on the chosen call."""

    def __init__(self, case: str = "clean", boom: int | None = None, bad_model: str = "") -> None:
        """Remember the case and which call fails."""
        self.case, self.boom, self.calls, self.bad_model = case, boom, [], bad_model

    def __call__(self, model: str, key: int) -> Fake:
        """A client for the next run."""
        self.calls.append((model, key))
        if self.boom == len(self.calls):
            raise LLMError("HTTP 429: quota used up")
        return Fake(self.case, model)


def go(tmp: Path, f: Factory, models: list[str], runs: int = 2, **kw: Any) -> tuple[int, list[str]]:
    """Run with a fake factory and no pause."""
    lines: list[str] = []
    code = run_all(
        models, ["clean"], runs, f, tmp / "b", tmp / "live", lines.append, pause=0, sleep=lambda s: None, **kw
    )
    return code, lines


def test_runs_saved_with_seconds_and_next_key(tmp_path: Path) -> None:
    """AC-BM2.1: two runs saved with meta.seconds and ran_at, one client per run on the next key."""
    f = Factory()
    assert go(tmp_path, f, [M])[0] == 0
    for n in (1, 2):
        meta = json.loads((tmp_path / "b/runs" / M / "clean" / f"{n}.json").read_text())["meta"]
        assert "seconds" in meta and "ran_at" in meta
    assert f.calls == [(M, 0), (M, 1)]


def test_saved_runs_skipped_and_force_reruns(tmp_path: Path) -> None:
    """AC-BM2.2: saved runs make no client; --force reruns them."""
    go(tmp_path, Factory(), [M])
    f = Factory()
    _, lines = go(tmp_path, f, [M])
    assert f.calls == [] and all("skipped" in x for x in lines)
    f2 = Factory()
    go(tmp_path, f2, [M], force=True)
    assert len(f2.calls) == 2


def test_live_run_seeds_run_one_without_a_call(tmp_path: Path) -> None:
    """AC-BM2.3: a valid #111 run is run 1; a failed one or another model's is not."""
    live = tmp_path / "live" / M
    live.mkdir(parents=True)
    run = json.loads((ROOT / "docs/live-runs" / M / "clean.json").read_text())
    (live / "clean.json").write_text(json.dumps(run))
    f = Factory()
    go(tmp_path, f, [M])
    assert len(f.calls) == 1 and (tmp_path / "b/runs" / M / "clean/1.json").exists()
    other = "gemini-3.1-flash-lite"
    (tmp_path / "live" / other).mkdir()
    (tmp_path / "live" / other / "clean.json").write_text(json.dumps(run))  # meta.model is another model
    (tmp_path / "live" / other / "clean.failed.json").write_text("{}")
    f2 = Factory()
    go(tmp_path, f2, [other], runs=1)
    assert len(f2.calls) == 1


def test_429_on_run_three_is_recorded_and_retried(tmp_path: Path) -> None:
    """AC-BM2.4: 3.failed.json holds the error, the model stops, other models go on, the next call retries run 3."""
    f = Factory(boom=3)
    other = "gemini-3.1-flash-lite"
    _, lines = go(tmp_path, f, [M, other], runs=4)
    d = tmp_path / "b/runs" / M / "clean"
    assert "429" in json.loads((d / "3.failed.json").read_text())["error"] and not (d / "4.json").exists()
    assert (tmp_path / "b/runs" / other / "clean/1.json").exists()
    f2 = Factory()
    go(tmp_path, f2, [M], runs=4)
    assert (d / "3.json").exists() and not (d / "3.failed.json").exists() and len(f2.calls) == 2


def test_default_plan_and_unknown_names() -> None:
    """AC-BM2.5: 3 models x 2 cases x 5 runs; an unknown model or case exits 2 with the valid list."""
    assert len(plan(list(config.MODELS), list(config.CASES), config.RUNS)) == 30
    lines: list[str] = []
    assert run_all(["nope"], ["clean"], 1, Factory(), Path("/nonexistent"), Path("/x"), lines.append) == 2
    assert config.MODELS[0] in " ".join(lines)
    assert run_all([M], ["nope"], 1, Factory(), Path("/nonexistent"), Path("/x"), lines.append) == 2


def test_nothing_calls_the_benchmark_in_tests_ci_hooks_or_deck() -> None:
    """AC-BM2.6: the test command, CI, git hooks and the deck build never call the benchmark."""
    dev = (ROOT / "scripts/dev.sh").read_text()
    test_fn = re.search(r"test_all\(\) \{.*?\n\}", dev, re.S)
    assert test_fn is not None
    files = [
        *(ROOT / ".github/workflows").glob("*.yml"),
        *(ROOT / "scripts/hooks").glob("*"),
        ROOT / "scripts/deck/make_deck.py",
    ]
    texts = [test_fn.group(0), *(p.read_text() for p in files if p.is_file())]
    assert not any(re.search(r"benchmark\.py|dev\.sh benchmark|--judge", t) for t in texts)
