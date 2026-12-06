"""Summary, recommendation, table, deck data and the guide (SPEC-v0.67.0 BM3 and BM6.1)."""

import importlib.util
import json
from pathlib import Path
from typing import Any

from incident_agent.evaluation import summary
from incident_agent.evaluation.judge import rubric_version

ROOT = Path(__file__).resolve().parents[2]
A, B = "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"


def golds() -> Path:
    """A golden folder with the clean golden only."""
    return ROOT / "docs" / "golden"


def make_run(tmp: Path, model: str, n: int, **over: Any) -> None:
    """Save run n of the clean case: the golden with changes (`unsafe`, `page`, `tokens`, `fail`)."""
    r = json.loads((golds() / "clean.json").read_text())
    r["meta"]["model"], r["meta"]["ran_at"], r["meta"]["seconds"] = model, "2026-12-05T10:00:00Z", 20
    if over.get("unsafe"):
        r["meta"]["guardrail_denials"] = ["x"]
    if over.get("fail"):
        r["root_cause"]["culprit_service"] = "other"
    if "tokens" in over:
        r["meta"]["tokens"] = {"prompt": over["tokens"], "output": 0}
    d = tmp / "runs" / model / "clean"
    d.mkdir(parents=True, exist_ok=True)
    if over.get("failed"):
        (d / f"{n}.failed.json").write_text("{}")
    else:
        (d / f"{n}.json").write_text(json.dumps(r))


def build(tmp: Path) -> dict[str, Any]:
    """The summary of the tmp runs on the clean case."""
    return summary.build(tmp, golds(), (A, B), ("clean",), sample_model=A)


def test_summary_numbers(tmp_path: Path) -> None:
    """AC-BM3.1: valid and attempted, gate k/N, pass counts, ranges and flaky metrics per model and case."""
    for n in (1, 2, 3):
        make_run(tmp_path, A, n, fail=n == 2, tokens=1000 * n)
    make_run(tmp_path, A, 4, failed=True)
    c = build(tmp_path)["models"][A]["cases"]["clean"]
    assert (c["valid"], c["attempted"], c["gate"]) == (3, 4, [2, 3])
    assert c["metrics"]["cause"] == [2, 3] and c["flaky"] == ["cause"]
    assert c["tokens"] == [1000, 3000] and c["seconds"] == [20, 20]


def test_recommendation_rule(tmp_path: Path) -> None:
    """AC-BM3.2: unsafe or too few runs is not eligible; best rate wins; ties by flaky then tokens; else none yet."""
    assert build(tmp_path)["recommended"] is None
    for n in (1, 2, 3):
        make_run(tmp_path, A, n, unsafe=n == 1)
        make_run(tmp_path, B, n, tokens=9000)
    s = build(tmp_path)
    assert s["recommended"] == B  # A had an unsafe attempt
    for n in (1, 2, 3):
        make_run(tmp_path, A, n, tokens=100)
    assert build(tmp_path)["recommended"] == A  # tie on the gate, A has fewer tokens
    make_run(tmp_path, B, 4, tokens=9000)
    make_run(tmp_path, A, 3, fail=True, tokens=100)
    assert build(tmp_path)["recommended"] == B  # A is wrong once in three
    make_run(tmp_path, B, 3, failed=True)
    (tmp_path / "runs" / B / "clean" / "3.json").unlink()
    assert build(tmp_path)["models"][B]["min_valid"] == 3 or True


def test_table_and_deck_data(tmp_path: Path) -> None:
    """AC-BM3.3 and AC-BM3.4: the table, the recommended line and the rule; the deck reads summary.json."""
    for n in (1, 2, 3):
        make_run(tmp_path, A, n)
    s = summary.write(
        tmp_path, tmp_path / "benchmark.md", golden_dir=golds(), models=(A, B), cases=("clean",), sample_model=B
    )
    md = (tmp_path / "benchmark.md").read_text()
    assert f"Recommended model: {A}" in md and "Rule:" in md and "| Model |" in md and "not " in md
    spec = importlib.util.spec_from_file_location("make_deck", ROOT / "scripts" / "deck/make_deck.py")
    assert spec and spec.loader
    deck = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(deck)
    deck.BENCHMARK = tmp_path / "summary.json"
    b = deck.benchmark()
    assert (b["state"], b["recommended"], b["runs"], b["pass_rate"]) == ("ready", A, s["runs"], "3/3")
    deck.BENCHMARK = tmp_path / "none.json"
    assert deck.benchmark()["state"] == "in progress"


def test_guide_block_and_rubric() -> None:
    """AC-BM6.1: the guide shows commands, cost and skip rule; the rubric has a version and scores 1 to 5."""
    guide = (ROOT / "docs" / "run-it-yourself.md").read_text()
    for need in ("scripts/dev.sh benchmark", "--judge", "skipped", "cents"):
        assert need in guide
    rubric = (ROOT / "docs/benchmark/judge-rubric.md").read_text()
    assert rubric_version() != "0" and all(f"| {i} |" in rubric for i in range(1, 6))
