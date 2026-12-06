#!/usr/bin/env python3
"""Keep the board in step with GitHub, in a few simple moves.

Usage: python scripts/board/sync_board.py [--dry-run]
Rules (the owner moves cards into Specification, In Development and Done; see the constitution):
- In Development + a pull request is merged  ->  move the card to Acceptance, but only a pull request merged after
  the card's last move into In Development counts (a card sent back for another round waits for a newer one).
- In Development + only open pull requests   ->  stays (Acceptance means merged).
- Done + the issue is still open             ->  close the issue as completed.
- A closed issue outside Acceptance and Done ->  move the card to Acceptance (rule: Close only via Acceptance),
  unless the owner moved the card after the issue closed.
- Unticked agent items in `Check before closing` keep a card out of Acceptance; `gates.py close` lists them.
Anything else is left alone. Needs gh with the project scope.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable

# ---- board and column names: the one source (the constitution says what they mean)

BOARD = "OnCall Agent Delivery Tracker"
BACKLOG = "Backlog"
SPECIFICATION = "Specification"
SPEC_REVIEW = "Spec Review"
IN_DEVELOPMENT = "In Development"
ACCEPTANCE = "Acceptance"
DONE = "Done"

COLUMNS = (BACKLOG, SPECIFICATION, SPEC_REVIEW, IN_DEVELOPMENT, ACCEPTANCE, DONE)
OWNER_TURN = frozenset({BACKLOG, SPEC_REVIEW, ACCEPTANCE})
AGENT_TURN = frozenset({SPECIFICATION, IN_DEVELOPMENT})

# Board colour and description per column: who acts, and the gate that moves a card in.
COLUMN_STYLE = {
    BACKLOG: ("BLUE", "Owner: drop ideas and requirements."),
    SPECIFICATION: ("ORANGE", "Agent: drafts spec and PRD. Gate 0 (owner): requirements are correct, start."),
    SPEC_REVIEW: ("BLUE", "Owner: reviews spec and PRD. The agent moves the card here when the draft is ready."),
    IN_DEVELOPMENT: ("ORANGE", "Agent: builds, tests, merges on green. Gate 1 (owner): spec approved."),
    ACCEPTANCE: (
        "BLUE",
        "Owner: accepts, or sends back to In Development. The agent moves the card here after the merge.",
    ),
    DONE: ("GRAY", "Gate 2 (owner): accepted and closed."),
}

# ---- close rules: where a closed issue sits, its reason and its checks

ITEM = re.compile(r"^\s*- \[( |x)\] (.+)$", re.M)
OWNER_MARK = "(owner)"
LINK = re.compile(r"https?://\S+|\]\(\S+\)|#\d+")


def unticked(body: str) -> tuple[list[str], list[str]]:
    """Return the unticked items under `Check before closing` as (agent items, owner items)."""
    section = (body or "").partition("**Check before closing**")[2].split("\n\n")[0]
    items = [t.strip() for mark, t in ITEM.findall(section) if mark == " "]
    return [i for i in items if not i.endswith(OWNER_MARK)], [i for i in items if i.endswith(OWNER_MARK)]


def stuck_items(body: str) -> list[str]:
    """Return the open items that are neither ticked nor marked `(owner)` with a link, so nobody owns them."""
    agent, owner = unticked(body)
    return agent + [i for i in owner if not LINK.search(i)]


def owner_items(card: dict) -> list[str]:
    """Return the unticked items that wait for the owner."""
    return unticked(card["body"])[1]


def comment_missing(last_comment: str, moved_at: str) -> bool:
    """True when a move left no comment: none at all, or the last one is older than the move (UTC strings)."""
    return bool(moved_at) and (not last_comment or last_comment < moved_at)


def standard_comment(pr_urls: list[str]) -> str:
    """Return the comment posted when a card moves to Acceptance: what was done, the PR, what the owner does."""
    prs = ", ".join(pr_urls) or "no pull request"
    return (
        f"Done and merged: {prs}. The card moved to Acceptance.\n\n"
        "To move to Done: tick the owner items under `Check before closing`.\n"
        "To push back: move the card to In Development and comment a few remarks."
    )


def comment_on_move(
    gh: Callable[..., object], number: int, moved_at: str, last_comment: str, pr_urls: list[str]
) -> None:
    """Post the standard comment after a move to Acceptance, unless a comment already came after the move."""
    if comment_missing(last_comment, moved_at):
        gh("issue", "comment", str(number), "--body", standard_comment(pr_urls))


def problems(card: dict) -> list[str]:
    """Return one message per broken close rule for a card (keys: number, status, state, comments, body).

    Optional keys `moved_at` and `last_comment` add the comment rule: every move to Acceptance or Spec Review
    (and every close) leaves a comment after the move (constitution: every close has a reason comment).
    """
    n, status, closed = card["number"], card["status"], card["state"] == "CLOSED"
    bad = []
    if (status in (ACCEPTANCE, SPEC_REVIEW) or closed) and comment_missing(
        card.get("last_comment", ""), card.get("moved_at", "")
    ):
        bad.append(f"#{n}: moved to {status} without a comment after the move (what was done, PR, owner next)")
    if closed and status not in (ACCEPTANCE, DONE):
        bad.append(f"#{n}: closed, card in {status}, expected Acceptance or Done")
    if closed and status != DONE and not card["comments"]:
        bad.append(f"#{n}: closed without a reason comment")
    agent = unticked(card["body"])[0]
    if agent and status != DONE and (closed or status == ACCEPTANCE):
        bad.append(f"#{n}: {len(agent)} unticked item(s) the agent can verify: {'; '.join(agent)}")
    return bad


# ---- sync

OWNER = "murilobellatini"
PROJECT = 1
REPO = "murilobellatini/oncall-agent"


def current_round_states(prs: list[dict], moved_at: str) -> list[str]:
    """Return the states of the pull requests that count for this round.

    A merged pull request older than `moved_at` (the card's last move into In Development) belongs to an
    earlier round and is skipped. Timestamps are GitHub UTC strings, so plain comparison orders them.
    """
    return [
        p["state"] for p in prs if not (p["state"] == "MERGED" and moved_at and (p.get("mergedAt") or "") < moved_at)
    ]


def next_move(
    status: str, issue_open: bool, pr_states: list[str], agent_open: int = 0, owner_moved_after_close: bool = False
) -> tuple[str | None, bool]:
    """Return (new status or None, close the issue?) for one card.

    pr_states holds the state of every pull request that closes the issue (OPEN, MERGED, CLOSED).
    A card reaches Acceptance only once a pull request is merged or the issue is closed, and only when
    `agent_open` (unticked items the agent can verify) is 0. `owner_moved_after_close` says the owner moved the
    card after the issue closed, so the closed-issue rule leaves it alone.
    """
    if status == DONE and issue_open:
        return None, True
    if agent_open:
        return None, False
    if status == IN_DEVELOPMENT and "MERGED" in pr_states:
        return ACCEPTANCE, False
    if status and not issue_open and not owner_moved_after_close and status not in (ACCEPTANCE, DONE):
        return ACCEPTANCE, False
    return None, False


def gh_json(*args: str) -> object:
    """Run a gh command and return its JSON output."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


def last_events(number: int) -> tuple[str, str]:
    """Return (time of the last status change, time of the last close) of one issue, over REST; \"\" if none."""
    events = gh_json("api", f"repos/{REPO}/issues/{number}/timeline?per_page=100")
    moved = [e["created_at"] for e in events if e["event"] == "project_v2_item_status_changed"]  # type: ignore[union-attr]
    closed = [e["created_at"] for e in events if e["event"] == "closed"]  # type: ignore[union-attr]
    return (max(moved, default=""), max(closed, default=""))


def last_comment_time(number: int) -> str:
    """Return the time of the last comment of one issue over REST; "" if none."""
    rows = gh_json("api", f"repos/{REPO}/issues/{number}/comments?per_page=100")
    return max((r["created_at"] for r in rows), default="")  # type: ignore[union-attr]


def gh_run(*args: str) -> object:
    """Run a gh command (no output needed)."""
    return subprocess.run(["gh", *args], check=True, capture_output=True)


def move_item(item_id: str, project_id: str, field_id: str, option_id: str) -> None:
    """Set the Status of one board item."""
    cmd = ["gh", "project", "item-edit", "--id", item_id, "--project-id", project_id]
    subprocess.run(
        [*cmd, "--field-id", field_id, "--single-select-option-id", option_id], check=True, capture_output=True
    )


def rest_issues() -> dict[int, dict]:
    """Read every issue over REST (number, state, comments, body), 100 per page; pull requests are skipped."""
    found: dict[int, dict] = {}
    page = 1
    while True:
        rows = gh_json("api", f"repos/{REPO}/issues?state=all&per_page=100&page={page}")
        found.update({r["number"]: r for r in rows if "pull_request" not in r})  # type: ignore[union-attr]
        if len(rows) < 100:  # type: ignore[arg-type]
            return found
        page += 1


def board_cards() -> list[dict]:
    """Return one dict per board card that is an issue: number, status, state, comments, body."""
    items = gh_json("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200")
    issues = rest_issues()
    cards = [
        {
            "number": n,
            "status": item.get("status", ""),
            "state": issues[n]["state"].upper(),
            "comments": issues[n]["comments"],
            "body": issues[n]["body"] or "",
        }
        for item in items["items"]  # type: ignore[index]
        if (n := item["content"].get("number")) in issues
    ]
    for c in cards:  # the comment rule needs the time of the last move and of the last comment
        if c["status"] in (ACCEPTANCE, SPEC_REVIEW):
            c["moved_at"] = last_events(c["number"])[0]
            c["last_comment"] = last_comment_time(c["number"])
    return cards


def main(argv: list[str]) -> int:
    """Read the board, apply the moves, print one line per change."""
    dry = "--dry-run" in argv
    items = gh_json("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200")
    issues = rest_issues()
    prs = gh_json("pr", "list", "--state", "all", "--limit", "200", "--json", "state,body,mergedAt,url")
    closing: dict[int, list[dict]] = {}
    for pr in prs:  # type: ignore[union-attr]
        for number in re.findall(r"(?i)\bcloses #(\d+)", pr["body"] or ""):
            closing.setdefault(int(number), []).append(pr)
    fields = gh_json("project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json")
    status_field = next(f for f in fields["fields"] if f["name"] == "Status")  # type: ignore[index]
    options = {o["name"]: o["id"] for o in status_field["options"]}
    project_id = gh_json("project", "view", str(PROJECT), "--owner", OWNER, "--format", "json")["id"]  # type: ignore[index]
    for item in items["items"]:  # type: ignore[index]
        number = item["content"].get("number")
        if number not in issues:
            continue
        issue = issues[number]
        status = item.get("status", "")
        is_open = issue["state"].upper() == "OPEN"
        moved_at = closed_at = ""
        if status == IN_DEVELOPMENT or (not is_open and status not in (ACCEPTANCE, DONE)):
            moved_at, closed_at = last_events(number)  # the card's current column is its last move
        new_status, close = next_move(
            status,
            is_open,
            current_round_states(closing.get(number, []), moved_at if status == IN_DEVELOPMENT else ""),
            len(unticked(issue["body"])[0]),
            bool(moved_at and closed_at and moved_at > closed_at),
        )
        if new_status:
            print(f"#{number}: {item['status']} -> {new_status}")
        if new_status and not dry:
            move_item(item["id"], project_id, status_field["id"], options[new_status])
        if new_status == ACCEPTANCE and not dry:
            urls = [p["url"] for p in closing.get(number, []) if p["state"] == "MERGED"]
            comment_on_move(gh_run, number, moved_at, last_comment_time(number), urls)
        if close:
            print(f"#{number}: Done, closing the issue")
        if close and not dry:
            subprocess.run(
                ["gh", "issue", "close", str(number), "--reason", "completed"], check=True, capture_output=True
            )
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
