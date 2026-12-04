#!/usr/bin/env python3
"""Turn the committed run files in docs/sample-runs/ into docs/site/deck-data.js for the answer deck (docs/site/deck.html).

Every number in the deck comes from here: the report JSON gives status, confidence, steps, tokens and actions;
the report's typed `steps` give the step by step story: type and category are copied, never inferred. The glossary
for the hover tooltips lives here once. Nothing is typed twice.

Usage: python scripts/make_deck.py     (re-run after refreshing the sample runs)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.journey.cases import case_names  # noqa: E402
from incident_agent.journey.cli import HINT, PI_BASE  # noqa: E402
from incident_agent.report.palette import COLOURS, DECK_VARS, step_meaning  # noqa: E402
from incident_agent.report.steps import CATEGORIES, TYPES  # noqa: E402

RUNS = ROOT / "docs" / "sample-runs"
SCENARIOS = ("clean", "rollback_fails", "injection", "flaky_tools")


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


def legend() -> dict[str, Any]:
    """The type and category names of the step legend, from the one names file (report/steps.py)."""
    return {"types": TYPES, "categories": CATEGORIES}


def load_run(name: str) -> dict[str, Any]:
    """Facts of one scenario from its committed report JSON and its log."""
    rep = json.loads((RUNS / f"{name}.json").read_text())
    steps = [{k: s[k] for k in ("n", "type", "category", "tool", "text")} for s in rep["steps"]]
    for step in steps:
        step["meaning"] = step_meaning(step)  # the colour name, from the report palette, never guessed in the page
    meta = rep["meta"]
    # a proposed call is an action, or a denied guard decision (no action follows a denial)
    calls = [
        s
        for s in steps
        if s["tool"] not in (None, "submit_report")
        and s["category"] != "failsafe"
        and (s["type"] == "action" or (s["type"] == "guard_decision" and s["text"].startswith("denied")))
    ]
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
        "retries": sum(1 for s in steps if s["type"] == "observation" and s["text"].startswith("retry,")),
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
    return {
        "max_steps": p.max_steps,
        "min_confidence": p.min_confidence,
        "max_mutations": p.max_mutations,
        "max_replicas": p.max_replicas,
        "rollback_window_min": p.rollback_window_min,
    }


def deck_data() -> dict[str, Any]:
    """Everything the deck page reads: version, colours, runs, policy limits, the step legend and the glossary."""
    return {
        "version": (ROOT / "VERSION").read_text().strip(),
        "colours": COLOURS,
        "deck_vars": DECK_VARS,
        "runs": {n: load_run(n) for n in SCENARIOS},
        "policy": policy(),
        "legend": legend(),
        "glossary": GLOSSARY,
        "journey": {"base": PI_BASE, "cases": case_names(), "hint": HINT},
    }


def main() -> None:
    """Write docs/site/deck-data.js."""
    data = deck_data()
    (ROOT / "docs" / "site" / "deck-data.js").write_text(
        "window.DECK=" + json.dumps(data, separators=(",", ":")) + ";\n"
    )
    print({n: (r["status"], r["steps"], r["tokens"]) for n, r in data["runs"].items()})


if __name__ == "__main__":
    main()
