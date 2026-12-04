#!/usr/bin/env python3
"""Print what each workflow costs in billed CI minutes, and fail when the budget is broken.

Usage: python scripts/ci_cost.py [--measure]
Reads .github/workflows/*.yml and .github/ci-budget.json. GitHub bills every job as at least one minute, so the
number of jobs matters more than their length. --measure counts the last 100 real runs per workflow through REST
(by hand, never in CI). Rule: constitution, spare the runner (SPEC-v0.51.0).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FLOWS = ROOT / ".github" / "workflows"
BUDGET = ROOT / ".github" / "ci-budget.json"
DRAFT_GUARD = "github.event.pull_request.draft == false"
REPO = "murilobellatini/oncall-agent"


def load_workflows(folder: Path = FLOWS) -> dict[str, dict]:
    """Read every workflow file by name (PyYAML reads the key `on` as True)."""
    return {p.stem: yaml.safe_load(p.read_text()) for p in sorted(folder.glob("*.yml"))}


def triggers(wf: dict) -> dict:
    """Return the trigger map of a workflow."""
    on = wf.get("on", wf.get(True)) or {}
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list):
        return dict.fromkeys(on)
    return on


def minutes(budget: dict, name: str, job: str) -> int:
    """Expected billed minutes of one job; unknown jobs count as 1 so a new job still raises the total."""
    return int(budget["workflows"].get(name, {}).get("jobs", {}).get(job, 1))


def runs_on_draft(wf: dict, job: str) -> bool:
    """Say whether a job runs on a draft pull request (it does unless it checks `draft == false`)."""
    return DRAFT_GUARD not in str(wf["jobs"][job].get("if", ""))


def job_minutes(flows: dict[str, dict], budget: dict, name: str, draft: bool) -> int:
    """Billed minutes of the jobs of one workflow that run on a pull request (a draft one when `draft`)."""
    wf = flows[name]
    return sum(minutes(budget, name, j) for j in wf["jobs"] if not draft or runs_on_draft(wf, j))


def pr_path(flows: dict[str, dict], budget: dict, draft: bool = False) -> int:
    """Sum the billed minutes of every job on a pull request event (a draft one when `draft`)."""
    return sum(job_minutes(flows, budget, n, draft) for n, wf in flows.items() if "pull_request" in triggers(wf))


def problems(flows: dict[str, dict], budget: dict) -> list[str]:
    """List every way the workflows break the budget file (AC-K2.2, AC-K2.3, AC-K1.2)."""
    out = []
    entries = budget["workflows"]
    for name, wf in flows.items():
        entry = entries.get(name)
        if entry is None:
            out.append(f"{name}: workflow missing in ci-budget.json")
            continue
        out += [f"{name}: job {j} missing in ci-budget.json" for j in wf["jobs"] if j not in entry.get("jobs", {})]
        if "pull_request" in triggers(wf) and not entry.get("pull_request"):
            out.append(f"{name}: runs on pull_request but has no reason in ci-budget.json")
        if "schedule" in triggers(wf) and name not in budget.get("allow_schedule", []):
            out.append(f"{name}: has a schedule trigger, paused until Dec 8")
    total = pr_path(flows, budget)
    if total > budget["limit_pr_minutes"]:
        out.append(f"PR path is {total} min, limit {budget['limit_pr_minutes']}")
    return out


def report(flows: dict[str, dict], budget: dict) -> str:
    """Render the table: triggers, jobs, billed minutes and whether it runs on pull requests."""
    rows = [f"{'workflow':<14}{'on':<40}{'jobs':>5}  {'billed':<14}on PR"]
    for name, wf in flows.items():
        on, jobs = triggers(wf), wf["jobs"]
        total = sum(minutes(budget, name, j) for j in jobs)
        main = budget["workflows"].get(name, {}).get("main_minutes")
        billed = f"{total}" + (f" (main {main})" if main else "")
        pr = (
            "no"
            if "pull_request" not in on
            else ("yes, ready only" if not any(runs_on_draft(wf, j) for j in jobs) else "yes")
        )
        rows.append(f"{name:<14}{', '.join(on):<40}{len(jobs):>5}  {billed:<14}{pr}")
    limit, draft = budget["limit_pr_minutes"], pr_path(flows, budget, True)
    rows.append(f"PR path: {pr_path(flows, budget)} min (limit {limit})   draft PR path: {draft}")
    return "\n".join(rows)


def measure() -> str:
    """Count the last 100 real runs per workflow through REST, to compare with the estimate by hand."""
    raw = subprocess.run(
        ["gh", "api", f"repos/{REPO}/actions/runs?per_page=100", "--jq", ".workflow_runs[] | [.name, .event] | @tsv"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    counts: dict[str, int] = {}
    for line in raw.splitlines():
        counts[line] = counts.get(line, 0) + 1
    return "\n".join(f"{n:>4}  {k.replace(chr(9), ', ')}" for k, n in sorted(counts.items(), key=lambda kv: -kv[1]))


def main(argv: list[str]) -> int:
    """Print the report (and the measured runs); exit 1 when the budget is broken."""
    budget = json.loads(BUDGET.read_text())
    flows = load_workflows()
    print(report(flows, budget))
    if "--measure" in argv:
        print("\nLast 100 runs:\n" + measure())
    found = problems(flows, budget)
    print("\n".join(found) if found else "budget: ok")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
