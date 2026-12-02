#!/usr/bin/env python3
"""Keep the board in step with GitHub, in a few simple moves.

Usage: python scripts/sync_board.py [--dry-run]
Rules (agents never move a card to Go or to Done, only the owner does):
- Go + a pull request is merged          ->  move the card to Review.
- Go + only open pull requests          ->  stays in Go (Review means merged).
- Done + the issue is still open         ->  close the issue as completed.
Anything else is left alone. Needs gh with the project scope.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

OWNER = "murilobellatini"
PROJECT = 1
GO, REVIEW, DONE = "Go (Claude works)", "Review (you check)", "Done"


def next_move(status: str, issue_open: bool, pr_states: list[str]) -> tuple[str | None, bool]:
    """Return (new status or None, close the issue?) for one card.

    pr_states holds the state of every pull request that closes the issue (OPEN, MERGED, CLOSED).
    A card reaches Review only once a pull request is merged; open ones keep it in Go.
    """
    if status == GO and "MERGED" in pr_states:
        return REVIEW, False
    if status == DONE and issue_open:
        return None, True
    return None, False


def gh_json(*args: str) -> object:
    """Run a gh command and return its JSON output."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


def main(argv: list[str]) -> int:
    """Read the board, apply the moves, print one line per change."""
    dry = "--dry-run" in argv
    items = gh_json("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200")
    issues = {
        i["number"]: i for i in gh_json("issue", "list", "--state", "all", "--limit", "200", "--json", "number,state")
    }  # type: ignore[union-attr,index]
    prs = gh_json("pr", "list", "--state", "all", "--limit", "200", "--json", "state,body")
    pr_states: dict[int, list[str]] = {}
    for pr in prs:  # type: ignore[union-attr]
        for number in re.findall(r"(?i)\bcloses #(\d+)", pr["body"] or ""):
            pr_states.setdefault(int(number), []).append(pr["state"])
    fields = gh_json("project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json")
    status_field = next(f for f in fields["fields"] if f["name"] == "Status")  # type: ignore[index]
    options = {o["name"]: o["id"] for o in status_field["options"]}
    project_id = gh_json("project", "view", str(PROJECT), "--owner", OWNER, "--format", "json")["id"]  # type: ignore[index]
    for item in items["items"]:  # type: ignore[index]
        number = item["content"].get("number")
        if number not in issues:
            continue
        new_status, close = next_move(
            item.get("status", ""), issues[number]["state"] == "OPEN", pr_states.get(number, [])
        )
        if new_status:
            print(f"#{number}: {item['status']} -> {new_status}")
            if not dry:
                subprocess.run(
                    [
                        "gh",
                        "project",
                        "item-edit",
                        "--id",
                        item["id"],
                        "--project-id",
                        project_id,
                        "--field-id",
                        status_field["id"],
                        "--single-select-option-id",
                        options[new_status],
                    ],
                    check=True,
                    capture_output=True,
                )
        if close:
            print(f"#{number}: Done, closing the issue")
            if not dry:
                subprocess.run(
                    ["gh", "issue", "close", str(number), "--reason", "completed"], check=True, capture_output=True
                )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
