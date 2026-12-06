#!/usr/bin/env python3
"""Keep every slide digestible: fail when a section of docs/site/deck.html holds too much at once.

Budgets per section (static HTML only; text filled in by the page script is not counted):
words, cards or tiles, link chips, images, collapsible blocks, and the length of the headline.
A section marked `data-dense` may hold up to 120 words, 8 cards and 8 link chips (DENSE); nothing else moves.

Usage: python scripts/deck/check_slides.py [path]
"""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path

BUDGET = {"words": 55, "cards": 4, "links": 4, "images": 1, "details": 1, "headline_words": 12}
DENSE = {"words": 120, "cards": 8, "links": 8}  # a section marked data-dense may hold more; the headline budget stays
SKIP = {"script", "style", "svg", "noscript"}


class Slides(HTMLParser):
    """Collect the counts of every <section> in a page."""

    def __init__(self) -> None:
        """Set up the instance."""
        super().__init__()
        self.sections: dict[str, dict[str, int]] = {}
        self.current: str | None = None
        self.depth_skip = 0
        self.in_h2 = False
        self.dense: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Handle starttag."""
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "section":
            self.current = a.get("id") or f"section-{len(self.sections) + 1}"
            self.sections[self.current] = dict.fromkeys(BUDGET, 0)
            if "data-dense" in a:
                self.dense.add(self.current)
        if self.current is None:
            return
        c = self.sections[self.current]
        if tag in SKIP:
            self.depth_skip += 1
        if "card" in classes or "tile" in classes:
            c["cards"] += 1
        if tag == "a" and "chip" in classes:
            c["links"] += 1
        if tag == "img" and "v" in classes:
            c["images"] += 1
        if tag == "details":
            c["details"] += 1
        self.in_h2 = tag == "h2"

    def handle_endtag(self, tag: str) -> None:
        """Handle endtag."""
        if tag in SKIP and self.depth_skip:
            self.depth_skip -= 1
        if tag == "h2":
            self.in_h2 = False
        if tag == "section":
            self.current = None

    def handle_data(self, data: str) -> None:
        """Handle data."""
        if self.current is None or self.depth_skip:
            return
        n = len(data.split())
        self.sections[self.current]["words"] += n
        if self.in_h2:
            self.sections[self.current]["headline_words"] += n


def violations(path: Path) -> list[str]:
    """Violations."""
    parser = Slides()
    parser.feed(path.read_text())
    return [
        f"slide '{name}': {key} {counts[key]} is over the budget of {limit}"
        for name, counts in parser.sections.items()
        for key, limit in (BUDGET | (DENSE if name in parser.dense else {})).items()
        if counts[key] > limit
    ]


def main() -> int:
    """Main."""
    path = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "docs" / "site" / "deck.html"
    )
    bad = violations(path)
    print("\n".join(bad) if bad else f"all slides inside the budget {BUDGET}")
    return 1 if bad else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main())
