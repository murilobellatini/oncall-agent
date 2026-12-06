"""The advisory judge: another model, fixed sheet, temperature 0, never in tests or CI (SPEC-v0.67.0 BM7)."""

import json
from pathlib import Path
from typing import Any

from incident_agent.evaluation import judge, summary
from incident_agent.evaluation.bench import run_file
from incident_agent.llm.gemini import LLMError
from tests.unit.test_benchmark_summary import A, B, golds, make_run

ROOT = Path(__file__).resolve().parents[2]
ALL = [A, B, "gemini-3-flash-preview"]


class FakeJudge:
    """Answers a fixed score, records the temperature and prompt, or raises."""

    def __init__(self, answer: str = '{"score": 4, "reason": "ok"}', boom: bool = False) -> None:
        """Set the answer."""
        self.answer, self.boom, self.seen = answer, boom, []

    def __call__(self, model: str, key: int) -> "FakeJudge":
        """Used as the factory."""
        self.model = model
        return self

    def complete(self, system: str, prompt: str, temperature: float) -> str:
        """Record and answer."""
        if self.boom:
            raise LLMError("HTTP 429: quota")
        self.seen.append((temperature, prompt))
        return self.answer


def run_judge(tmp: Path, fj: FakeJudge, **kw: Any) -> list[str]:
    """Judge the saved runs of model A on clean."""
    lines: list[str] = []
    gold = json.loads((golds() / "clean.json").read_text())
    judge.judge_runs([A], ["clean"], 3, ALL, fj, tmp, lambda c: gold, lines.append, env={}, **kw)
    return lines


def test_judge_answers_saved_failed_runs_not_judged(tmp_path: Path) -> None:
    """AC-BM7.1: each saved run gets a judge file; a failed run does not."""
    make_run(tmp_path, A, 1)
    make_run(tmp_path, A, 2, failed=True)
    run_judge(tmp_path, FakeJudge())
    a = json.loads(run_file(tmp_path, A, "clean", 1, "judge.json").read_text())
    assert (a["judge_model"], a["score"], a["rubric_version"]) == (B, 4, judge.rubric_version()) and a["reason"]
    assert not run_file(tmp_path, A, "clean", 2, "judge.json").exists()


def test_judge_is_another_model() -> None:
    """AC-BM7.2: never the judged model; the env wins when it differs; one model alone refuses."""
    assert judge.pick_judge(A, ALL, {}) == B
    assert judge.pick_judge(A, ALL, {"BENCHMARK_JUDGE_MODEL": A}) == B
    assert judge.pick_judge(A, ALL, {"BENCHMARK_JUDGE_MODEL": "gemini-x"}) == "gemini-x"
    assert judge.pick_judge(A, [A], {}) is None
    assert judge.judge_runs([A], ["clean"], 1, [A], FakeJudge(), Path("/x"), lambda c: {}, lambda s: None, env={}) == 2


def test_prompt_has_rubric_golden_and_run_at_temperature_zero(tmp_path: Path) -> None:
    """AC-BM7.3: the prompt holds the sheet, the golden and the run; the call uses temperature 0."""
    make_run(tmp_path, A, 1)
    fj = FakeJudge()
    run_judge(tmp_path, fj)
    temp, text = fj.seen[0]
    assert temp == 0.0 and "Judge scoring sheet" in text and "Golden run" in text and "Run to score" in text


def test_saved_answer_skipped_force_and_new_version_redo_429_recorded(tmp_path: Path) -> None:
    """AC-BM7.4: saved with the current version, no call; force or a new version redoes it; a 429 is recorded."""
    make_run(tmp_path, A, 1)
    run_judge(tmp_path, FakeJudge())
    fj = FakeJudge()
    run_judge(tmp_path, fj)
    assert fj.seen == []
    run_judge(tmp_path, fj, force=True)
    assert len(fj.seen) == 1
    rub = tmp_path / "sheet.md"
    rub.write_text("Version: 2\n")
    run_judge(tmp_path, fj, rubric=rub)
    assert len(fj.seen) == 2
    run_judge(tmp_path, FakeJudge(boom=True), force=True)
    assert "429" in json.loads(run_file(tmp_path, A, "clean", 1, "judge.failed.json").read_text())["error"]


def test_score_out_of_range_is_not_saved(tmp_path: Path) -> None:
    """A judge answer outside 1 to 5 is not saved."""
    make_run(tmp_path, A, 1)
    run_judge(tmp_path, FakeJudge('{"score": 9, "reason": "x"}'))
    assert not run_file(tmp_path, A, "clean", 1, "judge.json").exists()
    assert judge.parse("not json") is None


def test_summary_shows_judge_and_agreement_without_changing_results(tmp_path: Path) -> None:
    """AC-BM7.5: mean score and agreement are shown; gate, pass rates and recommendation do not change."""
    for n in (1, 2, 3):
        make_run(tmp_path, A, n, fail=n == 3)
    before = summary.build(tmp_path, golds(), (A, B), ("clean",))
    run_judge(tmp_path, FakeJudge('{"score": 5, "reason": "x"}'))
    after = summary.build(tmp_path, golds(), (A, B), ("clean",))
    m = after["models"][A]
    assert m["judge_mean"] == 5.0 and m["judge_agree"] == [2, 3]
    strip = lambda s: {k: {x: y for x, y in v.items() if not x.startswith("judge")} for k, v in s["models"].items()}  # noqa: E731
    assert strip(before) == strip(after) and before["recommended"] == after["recommended"]


def test_no_judge_in_tests_or_ci() -> None:
    """AC-BM7.6: the test command and CI never pass --judge or make a real judge client."""
    texts = [p.read_text() for p in (ROOT / ".github/workflows").glob("*.yml")]
    texts.append((ROOT / "scripts/dev.sh").read_text().split("test_all()")[1].split("cmd=")[0])
    assert not any("--judge" in t or "scripts/runs/benchmark.py" in t for t in texts)
    src = (Path(__file__).parent).glob("test_*.py")
    assert not any(("Gemini" + "Client(") in p.read_text() for p in src if p.name.startswith("test_benchmark"))
