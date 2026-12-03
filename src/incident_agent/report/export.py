"""Save a report as JSON, HTML and Markdown side by side."""

from __future__ import annotations

import json
from pathlib import Path

from incident_agent.report.markdown import render_markdown
from incident_agent.report.schema import IncidentReport
from incident_agent.report.web import render_html


def save_report(r: IncidentReport, folder: Path, base: str) -> list[Path]:
    """Write `<base>.json`, `<base>.html` and `<base>.md` in the folder; return the three paths."""
    folder.mkdir(parents=True, exist_ok=True)
    files = {
        ".json": json.dumps(r.to_dict(), indent=2),
        ".html": render_html(r),
        ".md": render_markdown(r),
    }
    paths = [folder / f"{base}{ext}" for ext in files]
    for path, text in zip(paths, files.values(), strict=True):
        path.write_text(text)
    return paths
