"""The report's icons as inline SVG symbols: drawn once, used by name. No image file, no external link."""

from __future__ import annotations

PATHS = {
    "alert": '<path d="M12 3 2.5 20h19L12 3z"/><path d="M12 10v4M12 17.5v.01"/>',
    "box": '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5v-9z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/>',
    "pulse": '<path d="M3 12h4l2.5-7 5 14L17 12h4"/>',
    "wrench": '<path d="M14.5 4.5a4.5 4.5 0 0 0 5 6L9 21a2.1 2.1 0 0 1-3-3l9.5-9.5"/>',
    "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15L6 16z"/><path d="M10 21h4"/>',
    "check": '<path d="M5 12.5 10 17.5 19 7.5"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "ext": '<path d="M14 4h6v6M20 4 10 14"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "doc": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    "chev": '<path d="M9 6l6 6-6 6"/>',
}


def sprite() -> str:
    """The hidden sprite with every symbol."""
    symbols = "".join(f'<symbol id="{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in PATHS.items())
    return f'<svg width="0" height="0" style="position:absolute"><defs>{symbols}</defs></svg>'


def icon(name: str) -> str:
    """One icon, by name."""
    return f'<svg aria-hidden="true"><use href="#{name}"/></svg>'
