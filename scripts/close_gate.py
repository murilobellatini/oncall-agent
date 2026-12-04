"""Pure rules of the close gate: where a closed issue sits, its reason and its checks (see the constitution)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from board_names import ACCEPTANCE, DONE  # noqa: E402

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


def problems(card: dict) -> list[str]:
    """Return one message per broken close rule for a card (keys: number, status, state, comments, body)."""
    n, status, closed = card["number"], card["status"], card["state"] == "CLOSED"
    bad = []
    if closed and status not in (ACCEPTANCE, DONE):
        bad.append(f"#{n}: closed, card in {status}, expected Acceptance or Done")
    if closed and status != DONE and not card["comments"]:
        bad.append(f"#{n}: closed without a reason comment")
    agent = unticked(card["body"])[0]
    if agent and status != DONE and (closed or status == ACCEPTANCE):
        bad.append(f"#{n}: {len(agent)} unticked item(s) the agent can verify: {'; '.join(agent)}")
    return bad
