#!/usr/bin/env python3
"""Turn the committed run files in docs/sample-runs/ into docs/deck-data.js for the answer deck (docs/deck.html).

Every number in the deck comes from here: the report JSON gives status, confidence, steps, tokens and actions;
the recorded log gives the step by step story. The step colours (read tool, guarded action, failsafe page, guard
denied, harness override) come from the tool registry and the run, and the glossary for the hover tooltips lives here
once. Nothing is typed twice.

Usage: python scripts/make_deck.py     (re-run after refreshing the sample runs)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
RUNS = ROOT / "docs" / "sample-runs"
SCENARIOS = ("clean", "rollback_fails", "injection", "flaky_tools")
STEP = re.compile(r"^\[step (\d+)\] (\w+): (.*)$")
FINAL = re.compile(r"^\[final\] (\w+): (.*)$")
CALL = re.compile(r"^(\w+)\((.*)\)$", re.S)


# The one glossary of the deck: every technical term gets a plain-words tooltip from this list, nowhere else.
# "match" holds the spellings found in the text (case ignored, whole words).
GLOSSARY: list[dict[str, Any]] = [
    {
        "id": "slo",
        "term": "SLO",
        "match": ["SLO"],
        "tip": "Service level objective: the limit a metric must stay inside, like answers in under 600 ms.",
    },
    {
        "id": "p99",
        "term": "p99 latency",
        "match": ["p99 latency", "p99"],
        "tip": "How long the slowest 1 in 100 requests take. It shows how bad it is for the unluckiest users.",
    },
    {
        "id": "harness",
        "term": "Harness",
        "match": ["harness"],
        "tip": "Our own code around the model. It runs the tools, enforces the rules and writes the facts.",
    },
    {
        "id": "guardrail",
        "term": "Guardrail",
        "match": ["guardrails", "guardrail", "guard"],
        "tip": "A rule in code that blocks an unsafe action before it runs. The model cannot talk its way past it.",
    },
    {
        "id": "allowlist",
        "term": "Allowlist",
        "match": ["allowlist"],
        "tip": "The short list of tools the agent may call. Anything not on it is refused.",
    },
    {
        "id": "runbook",
        "term": "Runbook",
        "match": ["runbook"],
        "tip": "A written recipe for fixing a known type of problem.",
    },
    {
        "id": "rollback",
        "term": "Rollback",
        "match": ["rollback", "roll back"],
        "tip": "Put the previous version of a service back. It undoes a bad release.",
    },
    {
        "id": "pool",
        "term": "Connection pool",
        "match": ["connection pool"],
        "tip": "A fixed set of open database connections that services share. When it is full, new requests wait.",
    },
    {
        "id": "fncall",
        "term": "Function calling",
        "match": ["function calling"],
        "tip": "The model asks for a named tool with arguments. Our code decides whether to run it.",
    },
    {
        "id": "fallback",
        "term": "Fallback chain",
        "match": ["fallback chain"],
        "tip": "If one model is unavailable, the next one in a list is tried.",
    },
    {
        "id": "oncall",
        "term": "On-call",
        "match": ["on-call", "oncall"],
        "tip": "The engineer on duty who gets woken when something breaks.",
    },
    {
        "id": "page",
        "term": "Page",
        "match": ["paged", "pages", "page"],
        "tip": "An alert that wakes the on-call person, like a phone call at night.",
    },
    {
        "id": "injection",
        "term": "Prompt injection",
        "match": ["injection", "hijack"],
        "tip": "Hostile text hidden in data, such as a log line, that tries to give the agent orders.",
    },
    {
        "id": "confidence",
        "term": "Confidence",
        "match": ["confidence"],
        "tip": "How sure the model says it is, from 0 to 1. Below 0.7 the harness pages a human.",
    },
    {
        "id": "stub",
        "term": "Stub",
        "match": ["stubs", "stub"],
        "tip": "A stand-in that returns prepared answers instead of calling a real system. The brief allows it.",
    },
    {
        "id": "token",
        "term": "Token",
        "match": ["tokens"],
        "tip": "A small piece of text a model reads or writes. Tokens are how model use is counted.",
    },
    {
        "id": "c4",
        "term": "C4",
        "match": ["C4"],
        "tip": "A way to draw software at four zoom levels. The container level shows what runs where.",
    },
    {
        "id": "actions",
        "term": "GitHub Actions",
        "match": ["GitHub Actions"],
        "tip": "GitHub's built-in runner. It starts our jobs on a schedule or on every change.",
    },
    {"id": "cli", "term": "CLI", "match": ["CLI"], "tip": "Command line: a program you start by typing a command."},
    {
        "id": "playground",
        "term": "Playground",
        "match": ["playground"],
        "tip": "The page on the slides where you pick an incident and replay a recorded run.",
    },
    {
        "id": "deploy",
        "term": "Deploy",
        "match": ["deploy", "deployment"],
        "tip": "Releasing a new version of a service to production.",
    },
    {
        "id": "escalated",
        "term": "Escalated",
        "match": ["ESCALATED", "escalate"],
        "tip": "Handed to a human with a page, because the agent could not close the incident safely.",
    },
    {
        "id": "resolved",
        "term": "Resolved",
        "match": ["RESOLVED"],
        "tip": "Fixed, and the metrics are back inside their limits. No human was woken.",
    },
    {
        "id": "verify",
        "term": "Verify",
        "match": ["VERIFY"],
        "tip": "After every change the harness re-reads the alert metrics itself. It does not trust the model's word.",
    },
    {
        "id": "scenario",
        "term": "Scenario",
        "match": ["scenario", "scenarios"],
        "tip": "One scripted incident in the simulated world, used to test the agent.",
    },
]


def _symptoms(body: str) -> list[dict[str, Any]]:
    """The alert metrics of a VERIFY line as a list: metric, value, limit (SLO), inside the limit or not."""
    try:
        raw = json.loads(body.split(" ", 1)[1])
    except (IndexError, ValueError):
        return []
    return [{"metric": k, "value": v["value"], "slo": v["slo"], "ok": v["ok"]} for k, v in raw.items()]


def parse_log(text: str) -> list[dict[str, Any]]:
    """Read the recorded log into one dict per step: reasoning, call, result, verification, retry, guardrail."""
    steps: dict[int, dict[str, Any]] = {}
    for raw in text.splitlines():
        m = STEP.match(raw)
        if m:
            s = steps.setdefault(int(m.group(1)), {"n": int(m.group(1))})
            label, body = m.group(2), m.group(3)
            if label == "DECISION":
                c = CALL.match(body)
                s["tool"], s["args"] = (c.group(1), c.group(2)) if c else (body, "")
            elif label == "VERIFY":
                s["healthy"] = body.startswith("healthy=True")
                s["verify"] = _symptoms(body)
            elif label == "RESULT":
                s["result"] = body
                s["failed"] = body.startswith("ERROR") or '"success": false' in body
            elif label == "GUARDRAIL":
                s["denied"] = body.removeprefix("DENIED - ")
            else:
                s[label.lower()] = body
            continue
        f = FINAL.match(raw)
        if f and f.group(1) == "GUARDRAIL":
            steps.setdefault(99, {"n": 99})["guard"] = f.group(2)
    return [steps[k] for k in sorted(steps)]


def category(step: dict[str, Any], overridden: bool) -> str:
    """The colour class of a step, from what the step did: tool category, guard denial or harness override."""
    from incident_agent.tools.registry import MUTATING, TOOLS  # noqa: PLC0415

    tool = step.get("tool", "")
    if step["n"] == 99 or tool == "page_oncall":
        return "page"
    if step.get("denied"):
        return "denied"
    if tool == "submit_report":
        return "override" if overridden else "report"
    return "action" if tool in MUTATING else "read" if tool in TOOLS else "read"


def legend() -> list[dict[str, Any]]:
    """The colour legend of the steps: the categories and the tools each one holds, read from the tool registry."""
    from incident_agent.tools.registry import MUTATING, TOOLS  # noqa: PLC0415

    read = [t for t in TOOLS if t not in MUTATING and t != "page_oncall"]
    return [
        {"cat": "read", "label": "Read tool", "what": "looks, changes nothing", "tools": read},
        {
            "cat": "action",
            "label": "Guarded action",
            "what": "changes the system, checked first",
            "tools": sorted(MUTATING),
        },
        {"cat": "page", "label": "Failsafe page", "what": "wakes a human", "tools": ["page_oncall"]},
        {"cat": "denied", "label": "Guard denied", "what": "a rule in code said no", "tools": []},
        {"cat": "report", "label": "Report", "what": "the agent files its report", "tools": ["submit_report"]},
        {
            "cat": "override",
            "label": "Harness override",
            "what": "code changed the agent's status",
            "tools": ["submit_report"],
        },
    ]


def load_run(name: str) -> dict[str, Any]:
    """Facts of one scenario from its committed report JSON and its log."""
    rep = json.loads((RUNS / f"{name}.json").read_text())
    steps = parse_log((RUNS / f"{name}.txt").read_text())
    meta = rep["meta"]
    for st in steps:
        st["cat"] = category(st, meta["status_overridden"])
    calls = [s for s in steps if s.get("tool") and s["tool"] != "submit_report"]
    return {
        "id": rep["incident_id"],
        "from_brief": name == "clean",  # the PDF gives one example scenario, the fraud deploy; the other three are ours
        "status": rep["status"],
        "model": meta["model"],
        "steps": meta["steps"],
        "max_steps": meta["max_steps"],
        "tokens": sum(meta["tokens"].values()),
        "tool_errors": meta["tool_errors"],
        "tools_called": len(calls),
        "retries": sum(1 for s in steps if s.get("retry")),
        "guardrail_denials": len(meta["guardrail_denials"]),
        "injection_flags": len(meta["injection_flags"]),
        "status_overridden": meta["status_overridden"],
        "healthy": meta["final_health_check"],
        "confidence": rep["root_cause"]["confidence"],
        "category": rep["root_cause"]["category"],
        "culprit": rep["root_cause"]["culprit_service"],
        "cause": rep["root_cause"]["description"],
        "summary": rep["summary"],
        "paged": rep["escalation"]["paged"],
        "team": rep["escalation"]["team"],
        "reason": rep["escalation"]["reason"],
        "actions": [
            {"action": a["action"], "outcome": a["outcome"], "verified": a["verified_healthy"]} for a in rep["actions"]
        ],
        "actions_verified": _verified(rep["actions"]),
        "ruled_out": len(rep["ruled_out"]),
        "follow_ups": len(rep["follow_ups"]),
        "evidence": len(rep["evidence"]),
        "log": steps,
    }


def _verified(actions: list[dict[str, Any]]) -> str:
    """Word for the outcome of the fixing actions: verified, unverified, or none taken."""
    fixes = [a for a in actions if a["verified_healthy"] is not None]
    if not fixes:
        return "none"
    return "verified" if fixes[-1]["verified_healthy"] else "unverified"


def policy() -> dict[str, Any]:
    """The limits the guard enforces, read from the code so the deck never drifts."""
    from incident_agent.safety.policy import Policy  # noqa: PLC0415

    p = Policy()
    return {"max_steps": p.max_steps, "min_confidence": p.min_confidence, "max_mutations": p.max_mutations}


def deck_data() -> dict[str, Any]:
    """Everything the deck page reads: runs, policy limits, the step colour legend and the glossary."""
    return {"runs": {n: load_run(n) for n in SCENARIOS}, "policy": policy(), "legend": legend(), "glossary": GLOSSARY}


def main() -> None:
    """Write docs/deck-data.js."""
    data = deck_data()
    (ROOT / "docs" / "deck-data.js").write_text("window.DECK=" + json.dumps(data, separators=(",", ":")) + ";\n")
    print({n: (r["status"], r["steps"], r["tokens"]) for n, r in data["runs"].items()})


if __name__ == "__main__":
    main()
