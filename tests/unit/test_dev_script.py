"""scripts/dev.sh holds the commands people run (SPEC-v0.32.0 Y2, Y5.5)."""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEV = str(ROOT / "scripts" / "dev.sh")


def dev(*args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run dev.sh with the given arguments and extra environment."""
    return subprocess.run([DEV, *args], capture_output=True, text=True, env={**os.environ, **env}, cwd=ROOT)


def test_no_or_unknown_command_prints_usage_and_exits_2() -> None:
    """AC-Y2.1: usage and exit code 2."""
    for args in ((), ("nonsense",)):
        got = dev(*args)
        assert got.returncode == 2 and "Usage: scripts/dev.sh" in got.stderr


def test_unknown_scenario_lists_the_valid_names() -> None:
    """AC-Y2.2: a wrong scenario fails and names the right ones."""
    got = dev("run", "nope")
    assert got.returncode == 2 and "clean" in got.stderr and "rollback_fails" in got.stderr


def test_dry_run_prints_each_command_and_runs_none() -> None:
    """AC-Y2.3: DEV_DRY=1 shows the commands only."""
    for args, needle in (
        (("test",), "pytest"),
        (("check",), "ruff check"),
        (("check", "types"), "mypy"),
        (("check", "trace"), "trace_report.py"),
        (("report",), "show_report.py"),
        (("run", "clean", "--offline"), "run.py --scenario clean --offline"),
        (("bundle",), "bundle_docs.py"),
        (("setup",), "pip install"),
    ):
        got = dev(*args, DEV_DRY="1")
        assert got.returncode == 0 and needle in got.stdout and "\n+ " in "\n" + got.stdout, args


def test_run_without_key_says_how_to_get_one() -> None:
    """AC-Y2.4: no key and no --offline: hint, exit 1."""
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
    got = subprocess.run(
        [DEV, "run", "clean"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={**env, "DEV_ENV_FILE": "/nonexistent"},
    )
    assert got.returncode == 1 and "--offline" in got.stderr and "aistudio" in got.stderr


def test_offline_run_resolves_and_report_shows_it() -> None:
    """AC-Y2.5 and AC-Y2.6: the scripted run resolves, saves a report, and `report` prints it."""
    got = dev("run", "clean", "--offline")
    assert got.returncode == 0 and "STATUS: RESOLVED" in got.stdout and "saved runs/clean-" in got.stdout
    rep = dev("report", "clean")
    assert rep.returncode == 0 and "STATUS: RESOLVED" in rep.stdout


def test_report_without_a_run_says_to_run_first(tmp_path: Path) -> None:
    """AC-Y2.6: no saved run: a hint and exit 1."""
    got = subprocess.run(
        ["python3", str(ROOT / "scripts" / "show_report.py"), "--runs-dir", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert got.returncode == 1 and "Run one first" in got.stdout


def test_bundle_prints_the_file_path(tmp_path: Path) -> None:
    """AC-Y5.5: dev.sh bundle writes the .txt and prints its path."""
    got = dev("bundle", str(tmp_path))
    version = (ROOT / "VERSION").read_text().strip()
    assert got.returncode == 0 and f"oncall-agent-solution-v{version}.txt" in got.stdout
    assert (tmp_path / f"oncall-agent-solution-v{version}.txt").exists()


def test_dry_commands_are_the_same_as_before() -> None:
    """AC-UI2.5: the commands a dry check prints are exactly the ones main ran."""
    got = dev("check", DEV_DRY="1")
    cmds = [ln for ln in got.stdout.splitlines() if ln.startswith("+ ")]
    tail = ["-m ruff check .", "-m ruff format --check .", "scripts/check_docstrings.py", "scripts/check_nesting.py"]
    tail += ["scripts/check_legacy_names.py", "-m mypy", "scripts/trace_report.py"]
    assert len(cmds) == 7 and all(c.endswith(t) for c, t in zip(cmds, tail, strict=True))


def test_scenarios_lists_the_code_scenarios() -> None:
    """AC-UI3.1: one line per scenario of scenarios(), name and description."""
    import sys

    sys.path.insert(0, str(ROOT / "src"))
    from incident_agent.sim.scenarios import scenarios

    got = dev("scenarios")
    assert got.returncode == 0
    for name, sc in scenarios().items():
        assert any(ln.split()[0] == name and sc.description in ln for ln in got.stdout.splitlines()), name


def test_scenarios_new_explains_how_to_add_one() -> None:
    """AC-UI3.2: names the file, the fields and the run command."""
    got = dev("scenarios", "--new")
    assert got.returncode == 0 and "src/incident_agent/sim/scenarios.py" in got.stdout
    assert "rollback_fails" in got.stdout and "injection" in got.stdout and "fail_tools" in got.stdout
    assert "scripts/dev.sh run <name> --offline" in got.stdout


def test_help_and_guide_list_the_scenarios_command() -> None:
    """AC-UI3.3: help and the run guide name `scenarios` and every scenario."""
    help_text = dev().stderr
    guide = (ROOT / "docs" / "run-it-yourself.md").read_text()
    for text in (help_text, guide):
        assert "scenarios" in text
        for name in ("clean", "rollback_fails", "injection", "flaky_tools"):
            assert name in text, name
