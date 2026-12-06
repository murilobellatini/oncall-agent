"""Golden scripted runs and live runs per model, and the one command that redoes them (SPEC-v0.60.0 LS1 to LS12)."""

import json
import os
import re
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from incident_agent.journey import cases
from incident_agent.journey.samples import (
    DEFAULT_MODEL,
    MODELS,
    SAMPLE_CASES,
    regen_golden,
    regen_live,
    save_sample,
)
from incident_agent.llm.gemini import LLMError
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"


class _FakeGemini(ScriptedLLM):
    """A stand-in for the live client: scripted answers, a Gemini name, no network."""

    def __init__(self, name: str, model: str = "gemini-fake") -> None:
        """Script the case and take a Gemini model name."""
        super().__init__(SCRIPTS[name])
        self.model = model


def _factory(made: list[str], case: str = "clean", answers: str | None = None) -> Callable[[str], Any]:
    """A client factory that records every client it makes (a made client is a model call); `answers` fakes a swap."""

    def make(model: str) -> _FakeGemini:
        """A fresh fake client for the pinned model, counted."""
        made.append(model)
        return _FakeGemini(case, answers or model)

    return make


def _run(names: list[str], models: list[str], docs: Path, made: list[str], **kw: Any) -> tuple[int, list[str]]:
    """Call regen_live with a counting fake and collect what it says."""
    lines: list[str] = []
    code = regen_live(names, models, _factory(made), docs, lines.append, **kw)
    return code, lines


def test_golden_is_scripted_and_live_runs_name_their_model() -> None:
    """AC-LS1: golden logs say scripted, never a real model; the sample runs are the default model's live runs."""
    for name in SAMPLE_CASES:
        golden = (DOCS / "golden" / f"{name}.txt").read_text().splitlines()[0]
        assert "OFFLINE-SCRIPT" in golden and "golden" in golden, name
        meta = json.loads((DOCS / "sample-runs" / f"{name}.json").read_text())["meta"]
        assert meta["model"] == DEFAULT_MODEL, name
        assert f"llm={DEFAULT_MODEL}" in (DOCS / "sample-runs" / f"{name}.txt").read_text().splitlines()[0]


def test_save_writes_json_and_log_without_clock_prefix(tmp_path: Path) -> None:
    """AC-LS2: one case gives `<case>.json` and `<case>.txt` carrying the model name and no wall-clock stamp."""
    save_sample("clean", _FakeGemini("clean"), tmp_path)
    log = (tmp_path / "clean.txt").read_text()
    assert json.loads((tmp_path / "clean.json").read_text())["meta"]["model"] == "gemini-fake"
    assert log.startswith("scenario=clean llm=gemini-fake") and not re.search(r"^\d\d:\d\d:\d\d ", log, re.M)


def test_regen_runs_one_case_with_a_fresh_client_and_rejects_unknown(tmp_path: Path) -> None:
    """AC-LS3: a named case redoes only that case with one fresh client; an unknown one stops with exit 2."""
    made: list[str] = []
    code, _ = _run(["injection"], [DEFAULT_MODEL], tmp_path, made)
    assert code == 0 and made == [DEFAULT_MODEL]
    assert {p.name for p in (tmp_path / "live-runs" / DEFAULT_MODEL).iterdir()} == {"injection.json", "injection.txt"}
    code, lines = _run(["nope"], [DEFAULT_MODEL], tmp_path, made)
    assert code == 2 and "unknown case" in lines[-1]


def test_journey_reads_the_sample_runs() -> None:
    """AC-LS4: the journey report of a case is the committed sample run, so it shows the Gemini model."""
    for name in SAMPLE_CASES:
        got = cases.report_for(name).meta["model"]
        assert got == json.loads((DOCS / "sample-runs" / f"{name}.json").read_text())["meta"]["model"]


def test_commands_exist_and_are_dry_runnable() -> None:
    """AC-LS5: `dev.sh samples` calls the live regeneration, `dev.sh golden` the offline one."""
    env = {**os.environ, "DEV_DRY": "1"}
    for args, want in ((["samples", "clean"], "regen_samples.py clean"), (["golden"], "regen_golden.py")):
        got = subprocess.run(
            [str(ROOT / "scripts" / "dev.sh"), *args], capture_output=True, text=True, env=env, cwd=ROOT
        )
        assert got.returncode == 0 and want in got.stdout, args


def test_saved_case_is_skipped_with_no_model_call(tmp_path: Path) -> None:
    """AC-LS6: a saved model and case is skipped and no client is made (skip when saved)."""
    made: list[str] = []
    _run(["clean"], ["gemini-3.1-flash-lite"], tmp_path, made)
    assert made == ["gemini-3.1-flash-lite"]
    code, lines = _run(["clean"], ["gemini-3.1-flash-lite"], tmp_path, made)
    assert code == 0 and len(made) == 1 and "skipped" in lines[-1]
    _run(["clean", "injection"], ["gemini-3.1-flash-lite"], tmp_path, made)
    assert len(made) == 2  # only injection ran


def test_force_reruns_a_saved_case_and_overwrites(tmp_path: Path) -> None:
    """AC-LS7: with force a saved case is rerun and its files are overwritten (--force reruns)."""
    out = tmp_path / "live-runs" / DEFAULT_MODEL
    out.mkdir(parents=True)
    (out / "clean.json").write_text("old")
    (out / "clean.txt").write_text("old")
    made: list[str] = []
    assert _run(["clean"], [DEFAULT_MODEL], tmp_path, made, force=True)[0] == 0 and made == [DEFAULT_MODEL]
    assert json.loads((out / "clean.json").read_text())["meta"]["model"] == DEFAULT_MODEL


def test_nothing_live_runs_under_test_check_ci_or_deck() -> None:
    """AC-LS8: nothing live runs under dev.sh test/check, CI or the deck build (nothing live runs under dev.sh test)."""
    dev = (ROOT / "scripts" / "dev.sh").read_text()
    for fn in ("check()", "test_all()"):
        body = dev.split(fn, 1)[1].split("\n}\n", 1)[0]
        assert "regen_samples" not in body and "samples" not in body, fn
    for path in [*(ROOT / ".github" / "workflows").glob("*.yml"), ROOT / "scripts" / "deck/make_deck.py"]:
        text = path.read_text()
        assert "regen_samples" not in text and "dev.sh samples" not in text, path.name
    assert "GEMINI_API_KEY" in (ROOT / "tests" / "conftest.py").read_text()


def test_golden_is_reproducible_offline(tmp_path: Path) -> None:
    """AC-LS10: the golden runs regenerate offline and equal the committed ones, so they stay the truth."""
    regen_golden(lambda n: ScriptedLLM(SCRIPTS[n]), tmp_path)
    for name in SAMPLE_CASES:
        for ext in ("json", "txt"):
            assert (tmp_path / f"{name}.{ext}").read_text() == (DOCS / "golden" / f"{name}.{ext}").read_text()


def test_live_runs_sit_per_model_and_feed_sample_runs_for_the_default(tmp_path: Path) -> None:
    """AC-LS11: runs go to live-runs/<model>/<case>; only the default model also fills sample-runs."""
    made: list[str] = []
    _run(["clean"], list(MODELS), tmp_path, made)
    assert made == list(MODELS)
    for model in MODELS:
        meta = json.loads((tmp_path / "live-runs" / model / "clean.json").read_text())["meta"]
        assert meta["model"] == model
    assert json.loads((tmp_path / "sample-runs" / "clean.json").read_text())["meta"]["model"] == DEFAULT_MODEL


def test_another_model_answering_is_a_recorded_failure(tmp_path: Path) -> None:
    """AC-LS12: a pinned model that does not answer is recorded as failed, no other model fills in, no sample copy."""
    lines: list[str] = []
    regen_live(["clean"], [DEFAULT_MODEL], _factory([], answers="gemini-other"), tmp_path, lines.append)
    out = tmp_path / "live-runs" / DEFAULT_MODEL
    assert "FAILED" in lines[-1] and not (out / "clean.json").exists() and not (tmp_path / "sample-runs").exists()
    assert "gemini-other answered" in json.loads((out / "clean.failed.json").read_text())["error"]

    class Down(_FakeGemini):
        """A model that errors on every call."""

        def generate(self, *a: Any, **k: Any) -> Any:
            """Fail like an unreachable model."""
            raise LLMError("HTTP 503")

    regen_live(["clean"], ["gemini-3.1-flash-lite"], lambda m: Down("clean", m), tmp_path, lines.append)
    assert "HTTP 503" in (tmp_path / "live-runs" / "gemini-3.1-flash-lite" / "clean.failed.json").read_text()


def test_model_and_all_flags_choose_the_models() -> None:
    """AC-LS12: `--model M` runs one model, `--all` the three, none by default beyond the default model."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("regen_samples", ROOT / "scripts" / "runs/regen_samples.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.parse([])[0] == [DEFAULT_MODEL]
    assert mod.parse(["--all", "injection", "--force"]) == (list(MODELS), ["injection"], True)
    assert mod.parse(["--model", "gemini-3.1-flash-lite", "clean"])[:2] == (["gemini-3.1-flash-lite"], ["clean"])


@pytest.mark.parametrize("model", MODELS)
def test_committed_live_runs_name_their_folder_model(model: str) -> None:
    """AC-LS11: every committed live run under live-runs/<model>/ was answered by that model."""
    for f in (DOCS / "live-runs" / model).glob("*.json"):
        if not f.name.endswith(".failed.json"):
            assert json.loads(f.read_text())["meta"]["model"] == model, f.name
