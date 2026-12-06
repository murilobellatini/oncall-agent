"""The "Every field of the report" section of a verbose run page: one closed block per key, plus the raw file links."""

from __future__ import annotations

import json
from typing import Any

from incident_agent.journey.shared import esc
from incident_agent.report.schema import IncidentReport


def _summary(value: Any) -> str:
    """The one-line hint beside a key: the value itself when short, otherwise how many items it holds."""
    if isinstance(value, list):
        return f"{len(value)} items"
    if isinstance(value, dict):
        return ", ".join(list(value)[:4]) + (" ..." if len(value) > 4 else "")
    text = str(value)
    return text if len(text) <= 80 else text[:80] + "..."


def all_fields(r: IncidentReport, raw_files: list[str]) -> str:
    """Every key of the report JSON as a closed block, with a link to each raw file."""
    links = " ".join(f'<a class="inl" href="{esc(name)}">{esc(name)}</a>' for name in raw_files)
    blocks = "".join(
        f'<details class="fld"><summary><b>{esc(key)}</b> <span class="sm2">{esc(_summary(value))}</span></summary>'
        f"<pre>{esc(json.dumps(value, indent=2, ensure_ascii=False))}</pre></details>"
        for key, value in r.to_dict().items()
    )
    return f'<section class="card" id="fields"><h2>Every field of the report</h2><p class="sm2">Raw files: {links}</p>{blocks}</section>'
