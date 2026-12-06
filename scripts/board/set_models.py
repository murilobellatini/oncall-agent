#!/usr/bin/env python3
"""Put the model on every card: the board fields "Spec model" and "Build model" follow the `Models:` line of the issue.

Usage: python scripts/board/set_models.py [--dry-run]
Creates the two single-select fields (Haiku, Sonnet, Opus) when missing, reads `Models: spec X, build Y` in every
open issue and sets the card fields that differ. Safe to run again. Needs gh with the project scope.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable

OWNER = "murilobellatini"
PROJECT = "1"
REPO = "murilobellatini/oncall-agent"
MODELS = ("Haiku", "Sonnet", "Opus")
FIELDS = ("Spec model", "Build model")
LINE = re.compile(r"^Models:\s*spec\s+(\w+)\b[^\n]*?\bbuild\s+(\w+)", re.IGNORECASE | re.MULTILINE)

Gh = Callable[..., str]


def parse_models(body: str) -> tuple[str, str] | None:
    """Return (spec model, build model) from the `Models:` line of an issue body, or None if absent or unknown."""
    found = LINE.search(body or "")
    if not found:
        return None
    names = {m.lower(): m for m in MODELS}
    pair = [names.get(g.lower()) for g in found.groups()]
    return (pair[0], pair[1]) if pair[0] and pair[1] else None


def missing_lines(issues: list[dict]) -> list[int]:
    """Return the numbers of the issues that carry no valid `Models:` line."""
    return [i["number"] for i in issues if parse_models(i["body"]) is None]


def card_edits(number: int, wanted: tuple[str, str], current: dict[str, str]) -> list[tuple[int, str, str]]:
    """Return the (issue, field, value) edits of one card whose field differs from the wanted model."""
    return [(number, f, v) for f, v in zip(FIELDS, wanted, strict=True) if current.get(f) != v]


def plan(issues: list[dict], current: dict[int, dict[str, str]]) -> list[tuple[int, str, str]]:
    """Return (issue, field, value) for each differing card field; cards off the board or without a line are skipped."""
    edits = []
    for issue in issues:
        wanted = parse_models(issue["body"])
        if wanted is not None and issue["number"] in current:
            edits += card_edits(issue["number"], wanted, current[issue["number"]])
    return edits


def ensure_fields(gh: Gh) -> dict[str, dict]:
    """Return the two model fields by name, creating the missing ones with the three options."""
    listed = json.loads(gh("project", "field-list", PROJECT, "--owner", OWNER, "--format", "json"))["fields"]
    have = {f["name"] for f in listed}
    missing = [f for f in FIELDS if f not in have]
    for name in missing:
        gh(
            "project", "field-create", PROJECT, "--owner", OWNER, "--name", name,
            "--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(MODELS),
        )  # fmt: skip
    if missing:
        listed = json.loads(gh("project", "field-list", PROJECT, "--owner", OWNER, "--format", "json"))["fields"]
    return {f["name"]: f for f in listed if f["name"] in FIELDS}


def apply(
    edits: list[tuple[int, str, str]], fields: dict[str, dict], items: dict[int, str], project: str, gh: Gh,
    dry_run: bool = False,
) -> list[str]:  # fmt: skip
    """Write the edits to the board (or only describe them with dry_run) and return one line per edit."""
    lines = []
    for number, field, value in edits:
        lines.append(f"#{number} {field} -> {value}")
        if dry_run:
            continue
        option = next(o["id"] for o in fields[field]["options"] if o["name"] == value)
        gh(
            "project", "item-edit", "--id", items[number], "--project-id", project,
            "--field-id", fields[field]["id"], "--single-select-option-id", option,
        )  # fmt: skip
    return lines


def run_gh(*args: str) -> str:
    """Run gh and return its output; a failure stops with gh's own message."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"gh {' '.join(args[:2])} failed: {done.stderr.strip()}")
    return done.stdout


def board_state(gh: Gh) -> tuple[dict[int, str], dict[int, dict[str, str]]]:
    """Return ({issue: item id}, {issue: current model field values}) for the cards on the board."""
    raw = gh("project", "item-list", PROJECT, "--owner", OWNER, "--format", "json", "--limit", "200")
    items, current = {}, {}
    for item in json.loads(raw)["items"]:
        number = (item.get("content") or {}).get("number")
        if number:
            items[number] = item["id"]
            current[number] = {f: item.get(f.lower(), "") for f in FIELDS}
    return items, current


def main(argv: list[str]) -> int:
    """Create the fields if needed, then set every card field that differs from its issue's `Models:` line."""
    dry = "--dry-run" in argv
    fields = ensure_fields(run_gh) if not dry else {}
    if dry and not fields:
        fields = {f: {"id": "", "options": [{"name": m, "id": ""} for m in MODELS]} for f in FIELDS}
    issues = json.loads(
        run_gh("issue", "list", "-R", REPO, "--state", "open", "--limit", "200", "--json", "number,body")
    )
    items, current = board_state(run_gh)
    project = json.loads(run_gh("project", "view", PROJECT, "--owner", OWNER, "--format", "json"))["id"]
    lines = apply(plan(issues, current), fields, items, project, run_gh, dry_run=dry)
    print("\n".join(lines) or "nothing to change")
    skipped = missing_lines(issues)
    print("no Models line: " + (", ".join(f"#{n}" for n in skipped) or "none"))
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
