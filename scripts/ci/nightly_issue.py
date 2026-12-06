#!/usr/bin/env python3
"""Report a failed nightly run: one Critical issue in In Development, later failures only add a comment.

Usage: python scripts/ci/nightly_issue.py <run id> <run url> [stage]
Needs gh with the repo and project scopes (BOARD_TOKEN in CI). A green run never calls this script.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from main_failure import Gh, place, real_gh  # noqa: E402

TITLE = "🔴 Nightly run failed"
REPRODUCE = "scripts/dev.sh run clean --offline && python scripts/checks/check_run.py clean"


def body_of(run_id: str, url: str, stage: str) -> str:
    """Return the issue body in the backlog shape, with the one-shot command to reproduce."""
    return (
        f"The nightly run failed at the {stage} stage, see the [failed run]({url}). "
        "Later failures are added here as comments. Fix it first, before any other card: [how the nightly works](https://github.com/murilobellatini/oncall-agent/blob/main/docs/nightly.md).\n\n"
        f"**Reproduce in one shot**\n```\n{REPRODUCE}\n```\n\n"
        "**Requirements**\n- Find the cause in the run log and fix it.\n\n"
        "**Check before closing**\n- [ ] The next nightly run is green: "
        "[nightly runs](https://github.com/murilobellatini/oncall-agent/actions/workflows/nightly-run.yml) (owner)\n\n"
        f"No PRD: opened by CI for run {run_id}.\nModels: spec Sonnet, build Sonnet"
    )


def open_issue(gh: Gh) -> int | None:
    """Return the number of the open nightly issue, else None."""
    found = json.loads(
        gh("issue", "list", "--state", "open", "--search", f'"{TITLE}" in:title', "--json", "number,title")
    )
    return next((i["number"] for i in found if i["title"] == TITLE), None)


def report(gh: Gh, run_id: str, url: str, stage: str = "scripted") -> str:
    """Comment on the open nightly issue, or create the Critical one; return one line."""
    known = open_issue(gh)
    if known:
        gh("issue", "comment", str(known), "--body", f"Failed again at the {stage} stage: [run {run_id}]({url}).")
        return f"nightly: added the result to #{known}"
    made = gh("issue", "create", "--title", TITLE, "--body", body_of(run_id, url, stage)).strip()
    place(gh, made, status="In Development", priority="1 Critical")
    return f"nightly: opened {made}"


def main(argv: list[str]) -> int:
    """Report the failed run in argv; one line, exit 1 when the issue could not be written."""
    if len(argv) not in (2, 3):
        print("usage: nightly_issue.py <run id> <run url> [stage]")
        return 1
    try:
        print(report(real_gh, argv[0], argv[1], *argv[2:]))
    except (RuntimeError, StopIteration, KeyError) as exc:
        print(f"nightly: could not write the issue ({exc})")
        return 1
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
