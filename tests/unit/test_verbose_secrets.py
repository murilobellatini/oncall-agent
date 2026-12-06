"""No key reaches a saved file (SPEC-v0.81.0 AC-VB2.4)."""

import json

from incident_agent.core.recorder import Recorder, scrub
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

from .verbose_util import folder, run_py

KEY = "AIza" + "SyFAKEKEYFORTESTS0123456789abcdefg"


def test_scrub_removes_env_keys_and_aiza_tokens(monkeypatch) -> None:
    """The scrub replaces each loaded key value and any AIza token."""
    monkeypatch.setenv("GEMINI_API_KEY_2", "plainsecretvalue")
    text = scrub(f"a plainsecretvalue b {KEY} c")
    assert "plainsecretvalue" not in text and "AIza" not in text and text.count("[redacted]") == 2


def test_no_saved_file_holds_the_key(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB2.4: with a key in the env and in a tool return, none of the three files holds it."""
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    rec = Recorder("clean", {"note": KEY}, World(scenarios()["clean"]))
    rec.tool_calls.append({"step": 1, "name": "x", "args": {}, "return": f"url?key={KEY}"})
    rec.write(tmp_path / "v.json")
    assert KEY not in (tmp_path / "v.json").read_text()
    run_py(tmp_path, monkeypatch, capsys, "--offline")
    for f in folder(tmp_path).iterdir():
        text = f.read_text()
        assert KEY not in text and "AIza" not in text, f.name
    json.loads((folder(tmp_path) / "verbose.json").read_text())
