#!/usr/bin/env python3
"""Turn the committed run files in docs/sample-runs/ into docs/deck-data.js for the answer deck (docs/deck.html).

Every number in the deck comes from here: the report JSON gives status, confidence, steps, tokens and actions;
the recorded log gives the step by step story. Nothing is typed by hand.

Usage: python scripts/make_deck.py     (re-run after refreshing the sample runs)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "docs" / "sample-runs"
SCENARIOS = ("clean", "rollback_fails", "injection", "flaky_tools")
STEP = re.compile(r"^\[step (\d+)\] (\w+): (.*)$")
FINAL = re.compile(r"^\[final\] (\w+): (.*)$")
CALL = re.compile(r"^(\w+)\((.*)\)$", re.S)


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
            elif label == "RESULT":
                s["result"] = body[:170]
                s["failed"] = body.startswith("ERROR") or '"success": false' in body
            else:
                s[label.lower()] = body[:260]
            continue
        f = FINAL.match(raw)
        if f and f.group(1) == "GUARDRAIL":
            steps.setdefault(99, {"n": 99})["guard"] = f.group(2)
    return [steps[k] for k in sorted(steps)]


def load_run(name: str) -> dict[str, Any]:
    """Facts of one scenario from its committed report JSON and its log."""
    rep = json.loads((RUNS / f"{name}.json").read_text())
    steps = parse_log((RUNS / f"{name}.txt").read_text())
    meta = rep["meta"]
    calls = [s for s in steps if s.get("tool") and s["tool"] != "submit_report"]
    return {
        "id": rep["incident_id"],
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
            {"action": a["action"], "outcome": a["outcome"][:90], "verified": a["verified_healthy"]}
            for a in rep["actions"]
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
    sys.path.insert(0, str(ROOT / "src"))
    from incident_agent.safety.policy import Policy  # noqa: PLC0415

    p = Policy()
    return {"max_steps": p.max_steps, "min_confidence": p.min_confidence, "max_mutations": p.max_mutations}


def main() -> None:
    """Write docs/deck-data.js."""
    data = {"runs": {n: load_run(n) for n in SCENARIOS}, "policy": policy()}
    (ROOT / "docs" / "deck-data.js").write_text("window.DECK=" + json.dumps(data, separators=(",", ":")) + ";\n")
    print({n: (r["status"], r["steps"], r["tokens"]) for n, r in data["runs"].items()})


if __name__ == "__main__":
    main()
