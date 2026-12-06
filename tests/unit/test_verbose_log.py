"""What the verbose log holds (SPEC-v0.81.0 VB2), with the scripted model and a fake Gemini client."""

import json
from typing import Any

from incident_agent.core.recorder import MAX_CHARS, Recorder, RecordingAgent, RecordingLLM, cut
from incident_agent.llm.gemini import GeminiClient
from incident_agent.llm.scripted import ScriptedLLM, script_for
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

from .verbose_util import folder, run_py

FAKE = "not" + "a" + "key"


def verbose_run(tmp_path, monkeypatch, capsys) -> tuple[dict, dict]:
    """Run clean offline, verbose; return the log and the report."""
    run_py(tmp_path, monkeypatch, capsys, "--offline")
    f = folder(tmp_path)
    return json.loads((f / "verbose.json").read_text()), json.loads((f / "report.json").read_text())


def test_input_part(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB2.1: the input holds scenario, params, system instructions, first data and tool names."""
    log, _ = verbose_run(tmp_path, monkeypatch, capsys)
    i = log["input"]
    assert log["verbose_version"] == 1 and i["scenario"] == "clean"
    assert i["params"]["max_steps"] == 12 and i["params"]["offline"] is True
    assert i["system"] and "03:" in i["first_data"] and "page_oncall" in i["tools"]


def test_tool_calls_match_the_steps(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB2.2: one entry per tool call, in order, with args and return, matching the report steps."""
    log, report = verbose_run(tmp_path, monkeypatch, capsys)
    seen = [s["tool"] for s in report["steps"] if s["type"] == "action" and s["tool"] != "submit_report"]
    assert [c["name"] for c in log["tool_calls"]] == seen
    assert all("return" in c and "args" in c and "seconds" in c for c in log["tool_calls"])
    assert [c["step"] for c in log["tool_calls"]] == sorted(c["step"] for c in log["tool_calls"])


def test_requests_through_a_fake_gemini_client() -> None:
    """AC-VB2.3: every step has the system, tools and usage, and no key, through GeminiClient."""
    script = ScriptedLLM(script_for("clean"))
    client = GeminiClient(api_key=FAKE, out=lambda _: None, live=False)

    def fake_post(model: str, body: dict[str, Any]) -> dict[str, Any]:
        """Answer like Gemini would, from the script."""
        r = script.generate(body["systemInstruction"]["parts"][0]["text"], body["contents"], [], None)
        usage = {"promptTokenCount": 5, "candidatesTokenCount": 2}
        return {"candidates": [{"content": r.content}], "usageMetadata": usage}

    client._post = fake_post  # type: ignore[method-assign]
    world = World(scenarios()["clean"])
    rec = Recorder("clean", {}, world)
    agent = RecordingAgent(world, RecordingLLM(client, rec), out=lambda _: None)
    agent.recorder = rec
    report = agent.run()
    assert len(rec.requests) >= report.meta["steps"] - 1 and rec.requests
    first = rec.requests[0]
    assert first["system"] and first["tools"] and first["usage"] == {"prompt": 5, "output": 2}
    assert FAKE not in json.dumps(rec.to_dict())


def test_long_strings_are_cut_and_history_is_a_delta(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB2.5: a string over the limit is cut with the marker; later requests hold only new messages."""
    out = cut("x" * (MAX_CHARS + 7))
    assert out.endswith("... [cut, 7 more characters]") and len(out) < MAX_CHARS + 40
    log, _ = verbose_run(tmp_path, monkeypatch, capsys)
    reqs = log["requests"]
    assert reqs[0]["history_from"] == 0 and len(reqs[0]["history"]) == 1
    assert reqs[1]["history_from"] == 1 and len(reqs[1]["history"]) == 2
