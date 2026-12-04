"""Tool calls print their name and duration in the run output (SPEC-v0.49.0 UI5)."""

import re
import sys
from pathlib import Path

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import run  # noqa: E402


def test_tool_calls_print_name_and_duration():
    """AC-UI5.5: one progress line per tool call with its name and seconds; none when no callback is given."""
    lines: list[str] = []
    Agent(World(scenarios()["clean"]), ScriptedLLM(SCRIPTS["clean"]), out=lambda s: None, progress=lines.append).run()
    assert lines and all(re.fullmatch(r"\d\d:\d\d:\d\d   tool \w+ took \d+\.\d\ds", ln) for ln in lines), lines
    quiet = Agent(World(scenarios()["clean"]), ScriptedLLM(SCRIPTS["clean"]), out=lambda s: None).run()
    assert quiet is not None


def test_every_run_line_has_a_time_and_time_never_goes_back():
    """AC-UI6.2: each agent step line and tool line starts with HH:MM:SS, in order."""
    lines: list[str] = []
    Agent(
        World(scenarios()["rollback_fails"]),
        ScriptedLLM(SCRIPTS["rollback_fails"]),
        out=lines.append,
        progress=lines.append,
    ).run()
    assert lines and all(re.match(r"\d\d:\d\d:\d\d ", ln) for ln in lines), lines[:3]
    times = [ln[:8] for ln in lines]
    assert times == sorted(times)


def test_stored_step_text_has_no_time():
    """AC-UI6.3: the stored step data is untouched, the time is added only when printing."""
    agent = Agent(World(scenarios()["clean"]), ScriptedLLM(SCRIPTS["clean"]), out=lambda s: None)
    agent.run()
    assert agent.step_log and not any(re.match(r"\d\d:\d\d:\d\d", s.line()) for s in agent.step_log)


def test_start_line_says_the_model_comes_from_dotenv():
    """AC-UI7.1: a value only in .env is shown as from .env, no warning."""
    lines = run.settings_lines({}, {"GEMINI_MODEL": "gemini-3.5-flash-lite"}, None, "gemini-3.5-flash-lite", 20)
    assert lines[0] == "  model gemini-3.5-flash-lite (from .env)"
    assert not any("warn" in ln for ln in lines)


def test_start_line_warns_when_the_shell_overrides_dotenv(tmp_path, monkeypatch):
    """AC-UI7.2: the shell value wins (as before), is shown as such, and a warning names .env."""
    env = tmp_path / ".env"
    env.write_text("GEMINI_MODEL=gemini-3.5-flash-lite\n")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash")
    shell = dict(__import__("os").environ)
    dotenv = run.load_dotenv(env)
    assert __import__("os").environ["GEMINI_MODEL"] == "gemini-3.5-flash"  # never overridden
    lines = run.settings_lines(shell, dotenv, None, "gemini-3.5-flash", 20)
    assert lines[0] == "  model gemini-3.5-flash (from shell, overrides .env)"
    assert any(ln.startswith("  warn") and ".env" in ln for ln in lines)
