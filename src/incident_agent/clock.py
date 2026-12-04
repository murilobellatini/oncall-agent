"""One clock for printed lines: local time as HH:MM:SS (same format as scripts/lib/ui.sh)."""

import time


def stamp() -> str:
    """Local time now, HH:MM:SS."""
    return time.strftime("%H:%M:%S")


def stamped(line: str) -> str:
    """Put the time in front of a line, once."""
    return f"{stamp()} {line}"
