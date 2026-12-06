#!/usr/bin/env python3
"""Merge ready PRs one at a time, first in first out; hand conflicts and red PRs back for a fix.

Usage: python scripts/board/merge_queue.py [--dry-run | --enqueue <pr> | --needs-fix]
Rules and design: specs/releases/SPEC-v0.23.0.md. The queue never resolves, rebases or force pushes:
it only updates a branch with main, squash-merges a green PR, labels `needs-fix` and comments.
Needs gh with repo and project scopes (BOARD_TOKEN in CI).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sync_board import IN_DEVELOPMENT  # noqa: E402

OWNER = "murilobellatini"
PROJECT = 1
FIELD = "Queue"
FIX = "needs-fix"
SELF_CHECK = "ci"  # the check that runs the queue step in ci.yml; it is still running, so it is not judged
SELF: dict[str, int | None] = {"pr": None}
MARKER = "<!-- merge-queue -->"
CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)")
GREEN_OK = {"SUCCESS", "NEUTRAL", "SKIPPED"}
RED_BAD = {"FAILURE", "CANCELLED", "TIMED_OUT", "ERROR", "ACTION_REQUIRED", "STARTUP_FAILURE"}


class GhError(RuntimeError):
    """A gh call failed; the message says the exit code and why."""


def issue_of(pr: dict) -> int | None:
    """Return the first issue number a PR closes, or None."""
    found = CLOSING.findall(pr.get("body") or "")
    return int(found[0]) if found else None


def latest_checks(rollup: list[dict], ignore: str = "") -> list[dict]:
    """Keep the newest entry per check name, so a cancelled run followed by a green one reads green (AC-K3.2).

    `ignore` names the check that is running this very queue step (it is still in progress, so it cannot be judged).
    """
    newest: dict[str, dict] = {}
    for i, c in enumerate(rollup):
        name = str(c.get("name") or c.get("context") or i)
        if name == ignore:
            continue
        old = newest.get(name)
        if old is None or str(c.get("completedAt") or c.get("startedAt") or "") >= str(
            old.get("completedAt") or old.get("startedAt") or ""
        ):
            newest[name] = c
    return list(newest.values())


def checks_state(rollup: list[dict], ignore: str = "") -> str:
    """Return green, red or pending from a PR's check rollup; no checks yet is pending."""
    if not rollup:
        return "pending"
    rollup = latest_checks(rollup, ignore)
    if not rollup:
        return "green"  # only the running check was there, and its earlier steps passed
    values = [str(c.get("conclusion") or c.get("state") or "").upper() for c in rollup]
    if any(v in RED_BAD for v in values):
        return "red"
    return "green" if all(v in GREEN_OK for v in values) else "pending"


def has_label(pr: dict, name: str) -> bool:
    """Say whether a PR carries a label."""
    return any(label["name"] == name for label in pr.get("labels", []))


def eligible(prs: list[dict], cards: dict) -> list[dict]:
    """Keep ready PRs whose card is In Development and that are not waiting for a fix (AC-Q1.1)."""
    out = []
    for pr in prs:
        card = cards.get(issue_of(pr) or -1)
        if not pr["isDraft"] and card and card[0] == IN_DEVELOPMENT and not has_label(pr, FIX):
            out.append(pr)
    return out


def number_new(gh: object, prs: list[dict], cards: dict, dry: bool) -> list[str]:
    """Give every eligible PR without a Queue number the next one, in PR order (AC-Q1.2)."""
    lines, top = [], max([c[1] or 0 for c in cards.values()] + [0])
    unnumbered = [
        pr for pr in sorted(eligible(prs, cards), key=lambda p: p["number"]) if cards[issue_of(pr)][1] is None
    ]
    for pr in unnumbered:
        issue = issue_of(pr)
        top += 1
        lines.append(f"queue: #{pr['number']} gets Queue {top}")
        cards[issue] = (cards[issue][0], top)
        if not dry:
            gh.set_queue(issue, top)  # type: ignore[attr-defined]
    return lines


def hand_back(gh: object, pr: dict, cause: str, dry: bool) -> str:
    """Label a PR needs-fix and comment once; never touch its branch (AC-Q3.1)."""
    n = pr["number"]
    if not dry:
        gh.label(n, FIX, True)  # type: ignore[attr-defined]
        gh.comment(  # type: ignore[attr-defined]
            n,
            f"{MARKER}\nThe queue could not merge this PR: {cause}. Fix it on top of main, push, "
            f"then run `python scripts/board/merge_queue.py --enqueue {n}`.",
        )
    return f"queue: #{n} {cause}, labelled {FIX}"


def step(gh: object, pr: dict, dry: bool) -> tuple[list[str], bool]:
    """Act on the first PR; return (lines, end the run?)."""
    n, state = pr["number"], pr["mergeStateStatus"]
    own = SELF_CHECK if n == SELF["pr"] else ""
    checks = checks_state(pr["statusCheckRollup"], own)
    if state == "DIRTY":
        return [hand_back(gh, pr, "conflict with main", dry)], False
    if checks == "red":
        return [hand_back(gh, pr, "checks are red", dry)], False
    if checks == "pending" or state not in ("BEHIND", "CLEAN"):
        return [f"queue: #{n} waits ({state}, checks {checks})"], True
    if state == "BEHIND":
        if dry or gh.update_branch(n):  # type: ignore[attr-defined]
            return [f"queue: #{n} is behind main, branch updated, wait for CI"], True
        return [hand_back(gh, pr, "conflict with main", dry)], False
    if not dry:
        gh.merge(n)  # type: ignore[attr-defined]
        gh.sync()  # type: ignore[attr-defined]
    return [f"queue: #{n} green and up to date, squash-merged"], True


def needs_fix(gh: object) -> list[int]:
    """Return the numbers of open PRs labelled needs-fix."""
    return sorted(p["number"] for p in gh.list_prs() if has_label(p, FIX))  # type: ignore[attr-defined]


def run(gh: object, dry: bool = False) -> list[str]:
    """Do one run: number new PRs, handle the line in order, merge at most one (AC-Q2.1)."""
    prs, cards = gh.list_prs(), gh.cards_by_issue()  # type: ignore[attr-defined]
    cards = dict(cards)
    lines = number_new(gh, prs, cards, dry)
    line = sorted(eligible(prs, cards), key=lambda p: (cards[issue_of(p)][1] or 10**9, p["number"]))  # type: ignore[index]
    fix = {p["number"] for p in prs if has_label(p, FIX)}
    for pr in line:
        more, stop = step(gh, pr, dry)
        lines += more
        if any(f"labelled {FIX}" in m for m in more):
            fix.add(pr["number"])
        if stop:
            break
    lines += [f"fix: #{n} needs an agent" for n in sorted(fix)]
    return lines


def enqueue(gh: object, n: int) -> list[str]:
    """Put a PR at the end of the line and clear needs-fix (AC-Q1.3)."""
    pr = next(p for p in gh.list_prs() if p["number"] == n)  # type: ignore[attr-defined]
    cards = gh.cards_by_issue()  # type: ignore[attr-defined]
    issue = issue_of(pr)
    if issue not in cards:
        raise GhError(f"#{n} closes no issue that is on the board")
    top = max([c[1] or 0 for c in cards.values()] + [0]) + 1
    gh.set_queue(issue, top)  # type: ignore[attr-defined]
    if has_label(pr, FIX):
        gh.label(n, FIX, False)  # type: ignore[attr-defined]
    return [f"queue: #{n} gets Queue {top}"]


class RealGh:
    """The real gh calls; every failure becomes a GhError with the exit code and stderr."""

    def gh(self, *args: str) -> str:
        """Run gh and return stdout."""
        done = subprocess.run(["gh", *args], capture_output=True, text=True)
        if done.returncode:
            raise GhError(f"gh failed (exit {done.returncode}): {done.stderr.strip()}")
        return done.stdout

    def list_prs(self) -> list[dict]:
        """Return open PRs with what the queue needs."""
        fields = "number,title,isDraft,body,labels,mergeStateStatus,statusCheckRollup"
        return json.loads(self.gh("pr", "list", "--state", "open", "--limit", "100", "--json", fields))

    def field(self) -> dict:
        """Return the Queue field of the board, creating it when missing."""
        fields = json.loads(self.gh("project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json"))
        found = next((f for f in fields["fields"] if f["name"] == FIELD), None)
        if found:
            return found
        self.gh("project", "field-create", str(PROJECT), "--owner", OWNER, "--name", FIELD, "--data-type", "NUMBER")
        return self.field()

    def cards_by_issue(self) -> dict:
        """Return {issue: (status, queue number or None)}; also remembers the item ids."""
        raw = self.gh("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200")
        self.items = {}
        out = {}
        for item in json.loads(raw)["items"]:
            number = (item.get("content") or {}).get("number")
            if number:
                self.items[number] = item["id"]
                queue = item.get(FIELD.lower())
                out[number] = (item.get("status", ""), int(queue) if queue else None)
        return out

    def set_queue(self, issue: int, number: int | None) -> None:
        """Write the Queue number on a card."""
        project = json.loads(self.gh("project", "view", str(PROJECT), "--owner", OWNER, "--format", "json"))["id"]
        args = [
            "project",
            "item-edit",
            "--id",
            self.items[issue],
            "--project-id",
            project,
            "--field-id",
            self.field()["id"],
        ]
        self.gh(*args, "--number", str(number)) if number is not None else self.gh(*args, "--clear")

    def update_branch(self, n: int) -> bool:
        """Merge main into the PR branch; False when GitHub refuses (a conflict)."""
        try:
            self.gh("pr", "update-branch", str(n))
        except GhError:
            return False
        return True

    def merge(self, n: int) -> None:
        """Squash-merge a PR."""
        self.gh("pr", "merge", str(n), "--squash")

    def comment(self, n: int, text: str) -> None:
        """Comment on a PR."""
        self.gh("pr", "comment", str(n), "--body", text)

    def label(self, n: int, name: str, add: bool = True) -> None:
        """Add or remove a label through the REST API (the PR edit command hits the projectCards error)."""
        path = f"repos/{{owner}}/{{repo}}/issues/{n}/labels"
        if not add:
            self.gh("api", "-X", "DELETE", f"{path}/{name}")
            return
        self.gh("label", "create", name, "--color", "D93F0B", "--force")
        self.gh("api", "-X", "POST", path, "-f", f"labels[]={name}")

    def sync(self) -> None:
        """Run the board sync so merged cards move to Acceptance."""
        subprocess.run([sys.executable, str(Path(__file__).parent / "sync_board.py")], check=True)


def have_gh_auth() -> bool:
    """Say whether a token is set or gh is logged in."""
    if os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"):
        return True
    return subprocess.run(["gh", "auth", "status"], capture_output=True).returncode == 0


def main(argv: list[str]) -> int:
    """Run the chosen mode; one line and exit 1 on any failure, nothing merged."""
    if not have_gh_auth():
        print("queue: no GitHub token, set GH_TOKEN (BOARD_TOKEN in CI)")
        return 1
    SELF["pr"] = int(argv[argv.index("--self") + 1]) if "--self" in argv else None
    try:
        gh = RealGh()
        if "--enqueue" in argv:
            lines = enqueue(gh, int(argv[argv.index("--enqueue") + 1]))
        elif "--needs-fix" in argv:
            lines = [str(n) for n in needs_fix(gh)]
        else:
            lines = run(gh, "--dry-run" in argv)
    except GhError as err:
        print(f"queue: {err}")
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
