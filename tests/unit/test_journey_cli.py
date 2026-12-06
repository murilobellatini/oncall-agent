"""The command `scripts/dev.sh journey` (AC-JK1 to JK5)."""

from pathlib import Path

from incident_agent.journey import build, cases, cli
from incident_agent.sim.scenarios import Scenario, scenarios

ROOT = Path(__file__).resolve().parents[2]
FILES = {"index.html", "report.html", "report.md", "issue.html", "issue.md", "notify.html", "email.txt"}


def _run(tmp_path, *argv, env=None, publish=None, live=None):  # noqa: ANN001, ANN002, ANN202
    """Run the command into a temp folder and return (exit code, printed lines)."""
    lines: list[str] = []
    kwargs = {"publish": publish} if publish else {}
    kwargs |= {"live": live} if live else {}
    code = cli.main([*argv, "--out", str(tmp_path / "j")], root=tmp_path, env=env or {}, out=lines.append, **kwargs)
    return code, lines


def test_renders_every_case_with_all_outputs(tmp_path):
    """AC-JK1: every committed sample and scenario gets its folder with chat, report (HTML, Markdown), issue and email."""
    code, lines = _run(tmp_path)
    assert code == 0, lines
    for name in cases.case_names():
        assert {p.name for p in (tmp_path / "j" / name).iterdir()} >= FILES, name
    assert {"clean", "rollback_fails", "injection", "flaky_tools"} <= set(cases.case_names())


def test_live_without_key_stops_with_the_free_key_link(tmp_path):
    """AC-JK2: no key, no run: the free-key link is printed."""
    code, lines = _run(tmp_path, "clean", "--live")
    assert code == 1 and any(cases.FREE_KEY in x for x in lines)
    assert not (tmp_path / "j" / "clean").exists()


def test_live_runs_a_case_that_is_not_a_sample(tmp_path, monkeypatch):
    """AC-JK2: with a key a new case runs the (here stubbed) model and gets its own outputs."""
    fresh = {**scenarios(), "fresh": Scenario("fresh", "new")}
    monkeypatch.setattr(cases, "scenarios", lambda: fresh)
    monkeypatch.setattr(build, "scenarios", lambda: fresh)
    calls = []

    def fake_live(name, key):  # noqa: ANN001, ANN202
        """A stand-in for the real model: the scripted run, recorded."""
        calls.append((name, key))
        return cases.run_scripted(name)

    code, lines = _run(tmp_path, "fresh", "--live", env={"GEMINI_API_KEY": "k"}, live=fake_live)
    assert code == 0 and calls == [("fresh", "k")]
    assert {p.name for p in (tmp_path / "j" / "fresh").iterdir()} >= FILES


def test_help_and_hint(tmp_path):
    """AC-JK3: --help says how to run other cases; every run ends with the hint."""
    code, lines = _run(tmp_path, "--help")
    text = "\n".join(lines)
    assert code == 0 and "scenarios --new" in text and "--live" in text and "--scenario-file" in text
    code, lines = _run(tmp_path, "clean")
    assert (
        lines[-1]
        == cli.HINT
        == "run another case: scripts/dev.sh journey <case> [--live]   (--help explains how to add one)"
    )


def test_publish_calls_the_script_and_prints_each_link(tmp_path):
    """AC-JK4: --publish runs the publish script once and prints the final link of each report."""
    calls = []
    code, lines = _run(tmp_path, "--publish", publish=lambda root, dry: calls.append(dry) or True)
    assert code == 0 and calls == [False]
    for name in cases.case_names():
        assert f"{cli.PI_BASE}/{name}/report.html" in "\n".join(lines)


def test_publish_script_takes_the_journey_folder_without_sudo():
    """AC-JK4: the script copies build/journey next to the mock and never calls sudo."""
    text = (ROOT / "scripts" / "ci" / "publish_pi.sh").read_text()
    assert "build/journey" in text and "sudo -n" not in text
    assert (ROOT / "scripts" / "dev.sh").read_text().count("journey)") == 1


def test_dry_run_publishes_nothing(tmp_path):
    """AC-JK5: --publish --dry-run stages and prints the links; the script is told it is a dry run."""
    calls = []
    code, lines = _run(tmp_path, "--publish", "--dry-run", publish=lambda root, dry: calls.append(dry) or True)
    assert code == 0 and calls == [True]
    assert any(cli.PI_BASE in x for x in lines)


def test_unknown_case_lists_the_valid_ones(tmp_path):
    """Usage error: a name that is not a case exits 2 and lists the valid names."""
    code, lines = _run(tmp_path, "nope")
    assert code == 2 and "clean" in lines[0]
