#!/usr/bin/env python3
"""Open one backlog card when the CI run on main fails, once per failing step.

Usage: python scripts/ci/main_failure.py <run id> <run url>
Creates the issue (run link, Priority 2 High, Package Delivery, Status Backlog) unless an open card names the
failing step (it then gets a comment) or, when the step is unknown, the run id. Needs gh with the repo and
project scopes (BOARD_TOKEN in CI).
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable

OWNER = "murilobellatini"
PROJECT = "1"
Gh = Callable[..., str]


def real_gh(*args: str) -> str:
    """Run gh and return stdout; any failure raises with the stderr."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"gh {' '.join(args[:2])} failed: {done.stderr.strip()}")
    return done.stdout


def title_of(run_id: str, step: str = "") -> str:
    """Return the issue title: named by the failing step (one cause, one card), else by the run id."""
    return f"Main CI failed: {step or f'run {run_id}'}"


def failed_step(gh: Gh, run_id: str) -> str:
    """Return the name of the first failed step of the run, or '' when it cannot be told."""
    try:
        out = gh(
            "run",
            "view",
            run_id,
            "--json",
            "jobs",
            "--jq",
            '[.jobs[].steps[] | select(.conclusion == "failure") | .name][0] // ""',
        )
    except RuntimeError:
        return ""
    return out.strip()


def body_of(run_id: str, url: str) -> str:
    """Return the issue body in the backlog shape."""
    return (
        f"The CI run on `main` failed, see the [failed run]({url}). Pull requests skip the browser tests, "
        "so this is the first sign.\n\n**Requirements**\n- Find the cause in the run log and fix it.\n\n"
        "**Check before closing**\n- [ ] The next run on `main` is green\n\n"
        f"No PRD: opened by CI for run {run_id}.\nModels: spec Sonnet, build Sonnet"
    )


def exists(gh: Gh, run_id: str, step: str = "") -> int | None:
    """Return the number of the card for this failure, else None.

    With a failed step: an open card with that title. Without: an issue of any state naming the run id.
    """
    title = title_of(run_id, step)
    state, query = ("open", f'"{step}" in:title') if step else ("all", f'"run {run_id}" in:title')
    found = json.loads(gh("issue", "list", "--state", state, "--search", query, "--json", "number,title"))
    return next((i["number"] for i in found if title == i["title"]), None)


def option(fields: list[dict], name: str, value: str) -> tuple[str, str]:
    """Return (field id, option id) of a single-select field value."""
    field = next(f for f in fields if f["name"] == name)
    return field["id"], next(o["id"] for o in field["options"] if o["name"] == value)


def place(gh: Gh, url: str, status: str = "Backlog", priority: str = "2 High") -> None:
    """Add the issue to the board and set Status, Priority and Package."""
    item = json.loads(gh("project", "item-add", PROJECT, "--owner", OWNER, "--url", url, "--format", "json"))["id"]
    listed = json.loads(gh("project", "field-list", PROJECT, "--owner", OWNER, "--format", "json"))
    project_id = json.loads(gh("project", "view", PROJECT, "--owner", OWNER, "--format", "json")).get("id", "")
    for name, value in (("Status", status), ("Priority", priority), ("Package", "Delivery")):
        fid, oid = option(listed["fields"], name, value)
        gh(
            "project",
            "item-edit",
            "--id",
            item,
            "--project-id",
            project_id,
            "--field-id",
            fid,
            "--single-select-option-id",
            oid,
        )


def run(gh: Gh, run_id: str, url: str) -> str:
    """Create the card for a failed run unless one exists; return one line."""
    step = failed_step(gh, run_id)
    known = exists(gh, run_id, step)
    if known:
        if step:
            gh("issue", "comment", str(known), "--body", f"Failed again at the same step: [run {run_id}]({url}).")
        return f"main failure: run {run_id} already has #{known}"
    made = gh("issue", "create", "--title", title_of(run_id, step), "--body", body_of(run_id, url)).strip()
    place(gh, made)
    return f"main failure: opened {made}"


def main(argv: list[str]) -> int:
    """Open the card for the run in argv; one line, exit 1 on failure."""
    if len(argv) != 2:
        print("usage: main_failure.py <run id> <run url>")
        return 1
    try:
        print(run(real_gh, argv[0], argv[1]))
    except (RuntimeError, StopIteration, KeyError) as exc:
        print(f"main failure: could not open the card ({exc})")
        return 1
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
