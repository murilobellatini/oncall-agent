#!/usr/bin/env python3
"""Say in a few REST calls whether a scheduled workflow has anything to do, so an idle run ends in seconds.

Usage: python scripts/precheck.py queue|sync     (needs gh; prints `work: ...` or `idle: ...`, sets `work=` for the job)
queue: work only when an open PR is ready (not a draft, not labelled needs-fix).
sync:  work when a PR is ready, a PR merged in the last window, or a Done card still has an open issue.
Rule: constitution, spare the runner. Pure rules are the functions below; the calls are in `fetch`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta

REPO = "murilobellatini/oncall-agent"
OWNER = "murilobellatini"
FIX = "needs-fix"
WINDOW = timedelta(hours=2)


def ready_prs(prs: list[dict]) -> list[int]:
    """Return the numbers of open PRs the queue could handle: not a draft, not waiting for a fix."""
    return [p["number"] for p in prs if not p.get("draft") and FIX not in {x["name"] for x in p.get("labels", [])}]


def merged_since(closed_prs: list[dict], now: datetime) -> list[int]:
    """Return the numbers of PRs merged within the window, so their cards may need moving."""
    out = []
    for p in closed_prs:
        merged = p.get("merged_at")
        if merged and now - datetime.fromisoformat(merged.replace("Z", "+00:00")) <= WINDOW:
            out.append(p["number"])
    return out


def done_but_open(done_numbers: list[int], open_numbers: list[int]) -> list[int]:
    """Return the issues whose card is Done but that are still open: the sync must close them."""
    return sorted(set(done_numbers) & set(open_numbers))


def decide(mode: str, ready: list[int], merged: list[int], done_open: list[int]) -> tuple[bool, str]:
    """Return (work?, reason) for the queue or the sync."""
    if ready:
        return True, f"ready PRs {ready}"
    if mode == "sync" and merged:
        return True, f"PRs merged recently {merged}"
    if mode == "sync" and done_open:
        return True, f"Done cards with an open issue {done_open}"
    return False, "no ready PR" + (", no recent merge, no Done card to close" if mode == "sync" else "")


def gh_json(*args: str) -> object:
    """Run gh and parse its JSON output."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(done.stdout or "null")


def fetch(mode: str) -> tuple[list[int], list[int], list[int]]:
    """Read what `decide` needs: REST for PRs and issues; one project read only for the sync."""
    base = f"repos/{REPO}"
    ready = ready_prs(gh_json("api", f"{base}/pulls?state=open&per_page=100"))  # type: ignore[arg-type]
    if mode != "sync" or ready:
        return ready, [], []
    closed = gh_json("api", f"{base}/pulls?state=closed&sort=updated&direction=desc&per_page=20")
    merged = merged_since(closed, datetime.now(UTC))  # type: ignore[arg-type]
    if merged:
        return ready, merged, []
    items = gh_json("project", "item-list", "1", "--owner", OWNER, "--format", "json", "--limit", "200")
    done = [i["content"].get("number") for i in items["items"] if i.get("status") == "Done"]  # type: ignore[index]
    issues = gh_json("api", f"{base}/issues?state=open&per_page=100")
    return ready, [], done_but_open(done, [i["number"] for i in issues])  # type: ignore[union-attr]


def main(argv: list[str]) -> int:
    """Print the verdict and set `work=true|false`; on any error say work, so nothing is ever skipped by mistake."""
    mode = argv[0] if argv else "queue"
    try:
        work, why = decide(mode, *fetch(mode))
    except (subprocess.CalledProcessError, OSError, KeyError, ValueError) as err:
        work, why = True, f"precheck failed ({type(err).__name__}), running anyway"
    print(("work: " if work else "idle: ") + why)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"work={'true' if work else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
