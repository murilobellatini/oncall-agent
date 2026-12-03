#!/usr/bin/env python3
"""One-time, offline: give the committed sample runs typed steps, without a real model call (AC-T5.1, AC-T5.2).

Reads the old log lines, writes the new log format and the report `steps`, and marks the run
`meta.steps_source = "derived"` (a real run later says "recorded"). Safe to run twice: it skips derived runs.

Usage: python scripts/backfill_steps.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from incident_agent.report.steps import Step  # noqa: E402
from incident_agent.safety.guardrails import Guard  # noqa: E402

RUNS = ROOT / "docs" / "sample-runs"
OLD = re.compile(r"^\[(step (\d+)|final)\] (\w+): (.*)$")
CALL = re.compile(r"^(\w+)\((.*)\)$", re.S)
GUARDED = {"rollback_deployment", "restart_service", "scale_out", "page_oncall"}


def _cat(tool: str | None) -> str:
    """Category from the tool name, as the loop does."""
    return "guarded_action" if tool in GUARDED else "read"


def derive(lines: list[str], max_steps: int) -> list[Step]:
    """Old log lines (only the [step]/[final] ones) to typed steps, in the order the new loop writes them."""
    items = [OLD.match(x) for x in lines]
    out: list[Step] = []
    guard = Guard.__new__(Guard)
    for i, m in enumerate(items):
        if not m:
            raise ValueError(lines[i])
        if m.group(1) == "final":
            out.append(Step(out[-1].n, "action", "failsafe", m.group(4), "page_oncall", final=True))
            continue
        n = int(m.group(2) or 0)
        if n == max_steps - 1 and not any(s.type == "guard_decision" and s.category == "failsafe" for s in out):
            out.append(Step(n, "guard_decision", "failsafe", "step budget: only submit_report or page_oncall"))
        nxt = [x for x in items[i + 1 :] if x and x.group(2) == str(n)]
        out += _steps_for(n, m.group(3), m.group(4), nxt, out[-1].tool if out else None, guard)
    return out


def _steps_for(n: int, label: str, body: str, nxt: list[re.Match[str]], tool: str | None, guard: Guard) -> list[Step]:
    """The typed steps of one old log line; nxt are the later lines of the same step."""
    if label in ("THOUGHT", "REASONING"):
        call = next((CALL.match(x.group(4)) for x in nxt if x.group(3) == "DECISION"), None)
        tool = call.group(1) if call else None
        return [Step(n, "reasoning", _cat(tool), body)]
    if label == "DECISION":
        return _decision_steps(n, body, nxt, guard)
    if label == "GUARDRAIL":
        return []  # folded into the denied guard decision
    if label == "RETRY":
        return [Step(n, "observation", _cat(tool), "retry, " + body.removesuffix("; retrying once"), tool)]
    if label == "RESULT":
        return [Step(n, "observation", _cat(tool), body, tool)]
    if label == "VERIFY":
        return [Step(n, "observation", _cat(tool), "verify " + body, tool)]
    raise ValueError(f"unknown label {label}")


def _decision_steps(n: int, body: str, nxt: list[re.Match[str]], guard: Guard) -> list[Step]:
    """The steps of a DECISION line: a guard decision, then the action (or the submit and its rejection)."""
    c = CALL.match(body)
    tool = c.group(1) if c else body.split(" ")[0]
    denied = next((x.group(4) for x in nxt if x.group(3) == "GUARDRAIL"), None)
    if denied:
        return [Step(n, "guard_decision", _cat(tool), f"denied {tool}: {denied.removeprefix('DENIED - ')}", tool)]
    out: list[Step] = []
    if tool in GUARDED:
        why = guard.allowed_because(tool)
        out.append(Step(n, "guard_decision", "guarded_action", f"allowed {tool} ({why})", tool))
    if tool != "submit_report":
        return [*out, Step(n, "action", _cat(tool), body, tool)]
    out.append(Step(n, "action", "read", "submit_report", tool))
    if "(rejected:" in body:
        out.append(Step(n, "observation", "read", body.split(" ", 1)[1].strip("()"), tool))
    return out


def main() -> None:
    """Rewrite the four sample runs."""
    for jpath in sorted(RUNS.glob("*.json")):
        rep = json.loads(jpath.read_text())
        if rep["meta"].get("steps_source"):
            continue
        tpath = jpath.with_suffix(".txt")
        text = tpath.read_text().split("\n")
        idx = [i for i, x in enumerate(text) if OLD.match(x)]
        steps = derive([text[i] for i in idx], rep["meta"]["max_steps"])
        text[idx[0] : idx[-1] + 1] = [s.line() for s in steps]
        tpath.write_text("\n".join(text))
        rep["steps"] = [s.to_dict() for s in steps]
        rep["meta"]["schema_version"] = 2
        rep["meta"]["steps_source"] = "derived"
        jpath.write_text(json.dumps(rep, indent=2))
        print(jpath.name, len(steps), "steps")


if __name__ == "__main__":
    main()
