"""--scenario-file on run, journey, samples and benchmark, with fakes only (SPEC-v0.69.0 AC-SF7 to SF10)."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

from incident_agent.evaluation.bench import run_all
from incident_agent.journey import cases, cli
from incident_agent.journey.evaluation_tab import panel
from incident_agent.journey.samples import regen_live
from incident_agent.llm.scripted import ScriptedLLM, script_for
from incident_agent.sim.scenario_file import use_files
from incident_agent.sim.scenarios import scenarios

ROOT = Path(__file__).resolve().parents[2]
DEV = str(ROOT / "scripts" / "dev.sh")
MODEL = "gemini-3.5-flash-lite"


def dev(*args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run dev.sh as a dry run: it prints the commands instead of running them."""
    return subprocess.run(
        [DEV, *args], capture_output=True, text=True, env={**os.environ, "DEV_DRY": "1", **env}, cwd=ROOT
    )


def run_py(tmp_path: Path, monkeypatch, capsys, *argv: str) -> tuple[int, str, str]:
    """Run run.py main in this process, saving under tmp_path; returns (code, stdout, stderr)."""
    spec = importlib.util.spec_from_file_location("run_cli", ROOT / "run.py")
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["run.py", *argv])
    code = mod.main()
    out = capsys.readouterr()
    return code, out.out, out.err


class FakeLive(ScriptedLLM):
    """A live client stand-in: the generic script under a Gemini model name."""

    def __init__(self, name: str, model: str) -> None:
        """Play the generic script of the registered scenario."""
        sc = scenarios()[name]
        super().__init__(script_for(name, sc.rollback_fails, sc))
        self.model = model


def test_run_py_names_scenario_and_file_and_saves(scenario_file, tmp_path, monkeypatch, capsys) -> None:
    """AC-SF7: header with scenario and file, a report saved, RESOLVED text printed."""
    path = scenario_file()
    code, out, _ = run_py(tmp_path, monkeypatch, capsys, "--scenario-file", str(path), "--offline")
    assert code == 0 and f"scenario=mine (file {path}) llm=OFFLINE-SCRIPT" in out
    assert "STATUS: RESOLVED" in out and list((tmp_path / "runs").glob("mine-*/*.json"))


def test_run_py_bad_file_exits_2_before_any_model(scenario_file, tmp_path, monkeypatch, capsys) -> None:
    """AC-SF7: the errors on stderr, exit 2, nothing saved, no client made."""
    path = scenario_file(rolback_blocked=True)
    code, out, err = run_py(tmp_path, monkeypatch, capsys, "--scenario-file", str(path))
    assert code == 2 and "1 problem, nothing ran" in err and "rolback_blocked: unknown key" in err
    assert out == "" and not (tmp_path / "runs").exists()


def test_run_py_file_and_scenario_are_exclusive(scenario_file, tmp_path, monkeypatch, capsys) -> None:
    """AC-SF7: --scenario and --scenario-file together are refused."""
    try:
        run_py(tmp_path, monkeypatch, capsys, "--scenario", "clean", "--scenario-file", str(scenario_file()))
    except SystemExit as e:
        assert e.code == 2


def test_dev_run_passes_the_file_and_skips_the_name_check(scenario_file) -> None:
    """AC-SF8: dev.sh run --scenario-file hands the file to run.py; the key check stays without --offline."""
    path = str(scenario_file())
    got = dev("run", "--scenario-file", path, "--offline")
    assert got.returncode == 0 and f"run.py --scenario-file {path} --offline" in got.stdout
    no_key = dev("run", "--scenario-file", path, DEV_ENV_FILE="/nonexistent", GEMINI_API_KEY="")
    assert no_key.returncode == 1 and "No GEMINI_API_KEY" in no_key.stderr
    assert "run.py --scenario-file" in dev("samples", "--scenario-file", path).stdout.replace(
        "regen_samples.py", "run.py"
    )


def test_journey_with_a_file_offline_and_live(scenario_file, tmp_path) -> None:
    """AC-SF8: the journey of a file writes build/journey/<name>/report.html, offline and from the fake live run."""
    path = scenario_file(rollback_blocked=True)
    lines: list[str] = []
    out = tmp_path / "j"
    assert cli.main(["--scenario-file", str(path), "--out", str(out)], root=tmp_path, env={}, out=lines.append) == 0, (
        lines
    )
    assert (out / "mine" / "report.html").exists() and any("mine" in x and "ESCALATED" in x for x in lines)
    calls = []

    def fake_live(name: str, key: str):  # noqa: ANN202
        """The fake live run: records the call, plays the generic script."""
        calls.append((name, key))
        sc = scenarios()[name]
        from incident_agent.core.agent import Agent
        from incident_agent.sim.world import World

        return Agent(World(sc), FakeLive(name, "m"), out=lambda s: None).run()

    env = {"GEMINI_API_KEY": "k"}
    live = ["--scenario-file", str(path), "--live", "--out", str(tmp_path / "l")]
    assert cli.main(live, root=tmp_path, env=env, out=lines.append, live=fake_live) == 0
    assert calls == [("mine", "k")] and (tmp_path / "l" / "mine" / "report.html").exists()


def test_journey_bad_file_exits_2(scenario_file, tmp_path) -> None:
    """AC-SF7: a bad file stops the journey before any run."""
    lines: list[str] = []
    path = scenario_file(deploy={"at": "03:30"})
    assert (
        cli.main(["--scenario-file", str(path), "--out", str(tmp_path / "j")], root=tmp_path, env={}, out=lines.append)
        == 2
    )
    assert "nothing ran" in lines[0] and not (tmp_path / "j").exists()


def test_the_presentation_commands_are_unchanged(tmp_path) -> None:
    """AC-SF9: names, output lines and the journey path stay; the guide shows the JSON way."""
    assert "run.py --scenario clean --offline" in dev("run", "clean", "--offline").stdout
    listing = subprocess.run([DEV, "scenarios"], capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
    assert [x.split()[0] for x in listing[:4]] == ["clean", "flaky_tools", "injection", "rollback_fails"]
    assert listing[0] == f"{'clean':<16} v2.3.1 leak; rollback works"
    new = subprocess.run([DEV, "scenarios", "--new"], capture_output=True, text=True, cwd=ROOT).stdout
    assert "JSON" in new and "--scenario-file" in new
    assert cli.main(["clean", "--out", str(tmp_path / "j")], root=tmp_path, env={}, out=lambda s: None) == 0
    assert (tmp_path / "j" / "clean" / "report.html").exists() and cli.PI_BASE.endswith("/journey")


def test_samples_and_benchmark_save_runs_for_a_file_with_no_golden(scenario_file, tmp_path) -> None:
    """AC-SF10: runs saved under the file's name; the benchmark records them; the default cases still have goldens."""
    _, names = use_files(["--scenario-file", str(scenario_file())])
    assert names == ["mine"]
    docs, lines = tmp_path / "docs", []
    assert regen_live(names, [MODEL], lambda m: FakeLive("mine", m), docs, lines.append) == 0
    assert (docs / "live-runs" / MODEL / "mine.json").exists() and not (docs / "sample-runs").exists()
    bench: list[str] = []
    code = run_all(
        [MODEL], names, 2, lambda m, k: FakeLive("mine", m), tmp_path / "b", tmp_path / "x", bench.append, pause=0
    )
    assert code == 0 and (tmp_path / "b/runs" / MODEL / "mine/2.json").exists()
    assert json.loads((tmp_path / "b/runs" / MODEL / "mine/1.json").read_text())["status"] == "RESOLVED"
    assert not (ROOT / "docs/golden/mine.json").exists() and (ROOT / "docs/golden/clean.json").exists()


def test_evaluation_tab_says_no_approved_golden_and_how_to_make_one(scenario_file) -> None:
    """AC-SF10: no golden for the case: the tab says so and shows the command."""
    use_files(["--scenario-file", str(scenario_file())])
    report = cases.run_scripted("mine")
    html = panel(report, "mine")
    assert (
        "No approved golden for mine" in html
        and "scripts/dev.sh golden mine --from build/journey/mine/report.json" in html
    )
