#!/usr/bin/env python3
"""Generate section banners (SVG, no dependencies) from scripts/banners.json into docs/assets/banners/.

Usage: python scripts/make_banners.py        (re-run after editing banners.json or VERSION)
"""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets" / "banners"
ACCENT = "#5ab0ff"

# 24x24 stroke icons (Lucide-style paths)
ICONS: dict[str, list[str]] = {
    "shield": ["M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z", "M9 12l2 2 4-4"],
    "alert": ["M12 3l10 18H2z", "M12 10v5", "M12 18h.01"],
    "layers": ["M12 3l9 5-9 5-9-5z", "M3 13l9 5 9-5"],
    "loop": ["M4 12a8 8 0 0 1 14-5.3L20 9", "M20 4v5h-5", "M20 12a8 8 0 0 1-14 5.3L4 15", "M4 20v-5h5"],
    "check": ["M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z", "M8 12l3 3 5-6"],
    "file": ["M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z", "M14 3v5h5", "M9 13h6", "M9 17h6"],
    "bell": ["M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9", "M10 21a2 2 0 0 0 4 0"],
    "search": ["M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14z", "M16 16l5 5"],
    "wrench": ["M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"],
    "clipboard": [
        "M9 4h6v3H9z",
        "M7 5H6a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-1",
        "M8 12h8",
        "M8 16h5",
    ],
}


def banner_svg(b: dict, version: str) -> str:
    """One banner. 'large' is the hero; others are slim section headers."""
    large = b.get("size") == "large"
    w, h = 1280, 300 if large else 170
    icon = "".join(f'<path d="{d}"/>' for d in ICONS[b["icon"]])
    isz = 120 if large else 78
    grid = "".join(f'<path d="M{x} 0V{h}" />' for x in range(640, w, 64))
    tag = (
        (
            f'<text x="{w - 48}" y="{h - 30}" text-anchor="end" font-size="16" fill="#7f9bbf" letter-spacing="2">'
            f"AI-NATIVE · SPEC-DRIVEN · v{escape(version)}</text>"
        )
        if large
        else ""
    )
    tsz, ssz = (54, 24) if large else (38, 20)
    ty = h / 2 - (6 if large else 2)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(b["title"])}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1c36"/><stop offset="1" stop-color="#14396b"/></linearGradient></defs>
<rect width="{w}" height="{h}" rx="18" fill="url(#g)"/>
<g stroke="#ffffff" stroke-opacity=".05" stroke-width="1">{grid}</g>
<rect x="40" y="{(h - isz - 28) / 2}" width="{isz + 28}" height="{isz + 28}" rx="22" fill="#ffffff" fill-opacity=".07" stroke="{ACCENT}" stroke-opacity=".6"/>
<g transform="translate({40 + 14} {(h - isz - 28) / 2 + 14}) scale({isz / 24})" fill="none" stroke="{ACCENT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{icon}</g>
<g font-family="'Segoe UI',Helvetica,Arial,sans-serif">
<text x="{40 + isz + 28 + 32}" y="{ty}" font-size="{tsz}" font-weight="700" fill="#ffffff">{escape(b["title"])}</text>
<text x="{40 + isz + 28 + 32}" y="{ty + tsz * 0.9}" font-size="{ssz}" fill="#a9c1e0">{escape(b["subtitle"])}</text>
{tag}</g>
</svg>
'''


def main() -> None:
    """Main."""
    version = (ROOT / "VERSION").read_text().strip()
    OUT.mkdir(parents=True, exist_ok=True)
    for b in json.loads((ROOT / "scripts" / "banners.json").read_text()):
        (OUT / f"{b['id']}.svg").write_text(banner_svg(b, version))
        print("wrote", f"docs/assets/banners/{b['id']}.svg")


if __name__ == "__main__":
    main()
