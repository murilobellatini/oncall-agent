"""One command adds a scenario end to end, offline, idempotent, file driven (SPEC-v0.73.0 AD)."""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from incident_agent.evaluation import config
from incident_agent.journey.runs import render_runs
from incident_agent.llm.gemini import LLMError
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.sim import scenarios as sc_mod

ROOT = Path(__file__).resolve().parents[2]
NEW = ROOT / "scenarios" / "examples" / "payment-bad-deploy.json"
CASE = "payment_bad_deploy"


def _load(name: str, rel: str):
    """Import a script of scripts/ as a module."""
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


add = _load("add_scenario_t", "scripts/runs/add_scenario.py")
deck = _load("make_deck_add", "scripts/deck/make_deck.py")


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repo copy with the scenarios and goldens only; registered scenarios do not leak out of the test."""
    monkeypatch.setattr(sc_mod, "_CUSTOM", {})
    shutil.copytree(ROOT / "scenarios", tmp_path / "scenarios", ignore=shutil.ignore_patterns("examples"))
    shutil.copytree(ROOT / "docs" / "golden", tmp_path / "docs" / "golden")
    return tmp_path


def _deck(root: Path):
    """A fake deck build: slide 6 data from the files of the copy, written like deck-data.js."""

    def build() -> None:
        """Write the slide 6 data."""
        path = root / "docs" / "site" / "deck-data.js"
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(deck.slide6(root), sort_keys=True)
        if not path.exists() or path.read_text() != text:
            path.write_text(text)

    return build


def _run(root: Path, argv: list[str], **kw) -> tuple[int, list[str]]:
    """Run the command on the copy; returns the exit code and the lines."""
    lines: list[str] = []
    code = add.main(argv, root=root, deck=_deck(root), out=lines.append, **kw)
    return code, lines


def _files(root: Path) -> dict[str, bytes]:
    """Every file of the copy and its bytes."""
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


class Fake(ScriptedLLM):
    """A scripted client that answers under any model name: no network."""

    def __init__(self, model: str) -> None:
        """Script the clean case."""
        super().__init__(SCRIPTS["clean"])
        self.model = model


def test_new_scenario_file_gets_a_tab_a_row_per_run_and_a_journey_link(root: Path) -> None:
    """AC-AD1.1, AC-AD2.1, AC-AD2.3: offline, the file becomes a tab, its runs rows with a page; links printed."""
    code, lines = _run(root, [str(NEW), "--runs", "2"])
    assert code == 0, lines
    assert (root / "scenarios" / f"{CASE}.json").exists()
    s6 = deck.slide6(root)
    assert CASE in s6["cases"] and CASE in s6["focus"] and config.OFFLINE in s6["models"]
    rows = s6["rows"][config.OFFLINE][CASE]
    assert [r["n"] for r in rows] == [1, 2]
    for r in rows:
        assert r["golden"] is False and r["pass"] == {}
        assert r["page"].endswith(f"/journey/runs/{config.OFFLINE}/{CASE}/{r['n']}/report.html")
        html = (root / "build" / "journey" / "runs" / config.OFFLINE / CASE / str(r["n"]) / "report.html").read_text()
        assert "model-chip" in html and 'id="tab-eval"' in html
    assert (root / "build" / "journey" / CASE / "report.html").exists()
    text = "\n".join(lines)
    assert (
        f"deck.html#quality/{CASE}/{config.OFFLINE}" in text and f"runs/{config.OFFLINE}/{CASE}/2/report.html" in text
    )
    assert "warn    summary" in text and f"dev.sh golden {CASE} --from" in text
    for step in ("check", "simulate", "journey", "benchmark", "run pages", "summary", "deck"):
        assert any(line.split()[1:3][: len(step.split())] == step.split() for line in lines if line.startswith("  ")), (
            step
        )


def test_a_second_run_changes_nothing_and_says_so(root: Path) -> None:
    """AC-AD3.1: the repeat writes no file and ends with "nothing to do"."""
    assert _run(root, [str(NEW), "--runs", "2"])[0] == 0
    before = _files(root)
    code, lines = _run(root, [str(NEW), "--runs", "2"])
    assert code == 0 and _files(root) == before
    assert lines[-1].endswith("nothing to do")
    code, lines = _run(root, [str(NEW), "--runs", "3"])  # a changed input only adds what is new
    after = _files(root)
    assert code == 0 and set(after) - set(before) and all(after[k] == v for k, v in before.items() if "runs/" in k)


def test_new_model_on_an_existing_scenario_adds_only_its_row(root: Path) -> None:
    """AC-AD2.2: a model not in the code gets its row from its files; the other rows stay as they were."""
    assert _run(root, ["clean", "--runs", "1"])[0] == 0
    old = deck.slide6(root)
    code, lines = _run(
        root, ["clean", "--live", "--model", "new-model-x", "--runs", "2"], make_llm=lambda m, k: Fake(m)
    )
    assert code == 0, lines
    new = deck.slide6(root)
    assert set(new["models"]) - set(old["models"]) == {"new-model-x"} and new["models"][:3] == old["models"][:3]
    assert new["rows"][config.OFFLINE] == old["rows"][config.OFFLINE]
    assert list(new["rows"]["new-model-x"]) == ["clean"] and len(new["rows"]["new-model-x"]["clean"]) == 2
    assert all(r["golden"] for r in new["rows"]["new-model-x"]["clean"])


def test_a_failing_step_stops_the_rest_and_names_itself(root: Path) -> None:
    """AC-AD1.3: the model fails in the benchmark; later steps do not run and the line says which step."""
    calls: list[str] = []

    def flaky(model: str, key: int) -> Fake:
        """The simulation works, the first benchmark run gets a 429."""
        calls.append(model)
        if len(calls) > 1:
            raise LLMError("HTTP 429: quota used up")
        return Fake(model)

    code, lines = _run(root, ["clean", "--live", "--model", "m-x", "--runs", "1"], make_llm=flaky)
    assert code == 1
    assert any(line.startswith("  failed  benchmark") for line in lines)
    assert lines[-1] == "stopped at benchmark; not run: run pages, summary, deck"
    assert not (root / "docs" / "site" / "deck-data.js").exists()


def test_a_bad_file_or_bad_options_list_every_problem_and_write_nothing(root: Path) -> None:
    """AC-AD1.2: every problem at once, nothing written; a real model needs --live (offline is the default)."""
    bad = root / "bad.json"
    bad.write_text(json.dumps({"name": "Bad Name", "description": "x", "colour": 1}))
    before = _files(root)
    code, lines = _run(root, [str(bad)])
    assert code == 1 and "2 problems" in "\n".join(lines) and _files(root) == before
    code, lines = _run(root, ["--runs", "0", "--model", "gemini-x", "--nope"])
    assert code == 2 and "4 problems" in lines[1]


def test_run_pages_render_once_and_the_same_way(root: Path, tmp_path: Path) -> None:
    """AC-AD2.3: the second render skips every page; a forced render gives the same bytes."""
    assert _run(root, ["clean", "--runs", "2"])[0] == 0
    out = root / "build" / "journey"
    before = _files(out)
    assert render_runs(root / "docs" / "benchmark", out, say=lambda s: None) == (0, 2)
    assert render_runs(root / "docs" / "benchmark", out, force=True, say=lambda s: None) == (2, 0)
    assert _files(out) == before


def test_slide6_links_each_run_row_to_its_journey_and_opens_from_a_hash() -> None:
    """AC-AD2.4: the modal row has the external-link arrow to the run page; #quality/<case>/<model> opens it."""
    js = (ROOT / "docs" / "site" / "deck.js").read_text()
    assert '<a class="x" href="\'+r.page+\'"' in js and "th('journey','Journey')" in js
    assert "#quality" in js and "openQ(hm[2])" in js and "D.cases.forEach" in js
    assert "No golden for" in js and "scripts/dev.sh golden" in js
    data = deck.slide6()
    assert all(r["page"] for m in data["rows"].values() for rs in m.values() for r in rs)


def test_dev_sh_add_calls_the_script_and_the_guide_has_its_block() -> None:
    """AC-AD3.2: `scripts/dev.sh add` runs scripts/runs/add_scenario.py; the guide shows the command, cost and rule."""
    env = {"DEV_DRY": "1", "PATH": "/usr/bin:/bin"}
    out = subprocess.run(["scripts/dev.sh", "add", "x.json"], cwd=ROOT, env=env, capture_output=True, text=True)
    assert "scripts/runs/add_scenario.py x.json" in out.stdout
    guide = (ROOT / "docs" / "run-it-yourself.md").read_text()
    assert (
        "scripts/dev.sh add" in guide
        and "idempotent" in guide
        and "cents per run" in guide.replace("2 cents per run", "cents per run")
    )
