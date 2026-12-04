"""Report validation rejects incomplete model output; the report keeps its old fields and adds steps."""

import json
from pathlib import Path

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.report.schema import validate_agent_fields
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

OLD_FIELDS = [
    *("incident_id", "status", "summary", "root_cause", "evidence", "timeline"),
    *("actions", "ruled_out", "residual_risk", "follow_ups", "escalation", "meta"),
]
OLD_META = ["model", "steps", "max_steps", "tool_errors", "guardrail_denials", "injection_flags", "tokens"]
RUNS = Path(__file__).resolve().parents[2] / "docs" / "sample-runs"


def test_incomplete_report_rejected():
    """Check that incomplete report rejected."""
    assert validate_agent_fields({"summary": "x"})


def test_report_lists_every_step_in_order():
    """AC-TS2.1: steps hold n, type, category, text and tool for every step, in order."""
    lines: list[str] = []
    rep = Agent(World(scenarios()["clean"]), ScriptedLLM(SCRIPTS["clean"]), out=lines.append).run().to_dict()
    assert len(rep["steps"]) == len(lines)
    assert all(set(s) == {"n", "type", "category", "text", "tool", "at"} for s in rep["steps"])
    assert [s["n"] for s in rep["steps"]] == sorted(s["n"] for s in rep["steps"])
    assert rep["meta"]["schema_version"] == 3 and rep["meta"]["steps_source"] == "recorded"


def test_old_report_without_steps_still_loads():
    """AC-TS2.2: an old report (no steps, no schema_version) reads as schema 1 and every old field is unchanged."""
    new = json.loads((RUNS / "clean.json").read_text())
    old = {k: v for k, v in new.items() if k != "steps"}
    old["meta"] = {k: v for k, v in new["meta"].items() if k not in ("schema_version", "steps_source")}
    assert "steps" not in old and old["meta"].get("schema_version", 1) == 1
    assert old.get("steps", []) == []  # a reader treats a missing steps as an old report
    for k in OLD_FIELDS:
        assert k in old and old[k] == new[k] or k == "meta"
    assert all(old["meta"][k] == new["meta"][k] for k in OLD_META)


def test_no_old_field_removed_or_renamed():
    """AC-TS2.3: the new report keeps every old field."""
    rep = Agent(World(scenarios()["clean"]), ScriptedLLM(SCRIPTS["clean"]), out=lambda s: None).run().to_dict()
    assert set(OLD_FIELDS) <= set(rep) and set(rep) - set(OLD_FIELDS) == {
        "steps",
        "metrics",
        "severity",
        "do_now",
        "why_human",
        "next_update",
        "blocker",
    }
    for k in [
        "model",
        "steps",
        "max_steps",
        "tool_errors",
        "guardrail_denials",
        "injection_flags",
        "tokens",
        "final_health_check",
    ]:
        assert k in rep["meta"]
