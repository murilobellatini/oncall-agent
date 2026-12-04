#!/usr/bin/env python3
"""Report closed issues outside Acceptance, closes without a reason and unticked checks.

Usage: python scripts/check_close_gate.py [--text "<PR body>"]   (needs gh; exit 1 on any problem)
With --text, only the issues the PR closes are checked (the CI check on a pull request).
Rule: constitution, Close only via Acceptance. The move itself is done by scripts/sync_board.py.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from close_gate import owner_items, problems  # noqa: E402
from sync_board import board_cards  # noqa: E402

CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)")


def scoped(cards: list[dict], text: str) -> list[dict]:
    """Keep only the cards of the issues a PR body closes."""
    wanted = {int(n) for n in CLOSING.findall(text or "")}
    return [c for c in cards if c["number"] in wanted]


def main(argv: list[str]) -> int:
    """Check the cards (all, or those a PR closes), print one line per problem and the owner's open items."""
    cards = board_cards()
    if "--text" in argv:
        cards = scoped(cards, argv[argv.index("--text") + 1])
    bad = [p for c in cards for p in problems(c)]
    for c in cards:
        for item in owner_items(c) if c["status"] == "Acceptance" else []:
            print(f"#{c['number']}: owner to tick: {item}")
    for line in bad:
        print(line)
    print("close gate: " + (f"failed, {len(bad)} problem{'s' * (len(bad) != 1)}" if bad else "ok"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
