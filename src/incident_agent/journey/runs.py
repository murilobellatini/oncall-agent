"""One journey page per saved benchmark run, rendered from its file: `journey/runs/<model>/<case>/<n>/report.html`."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

from incident_agent.journey.build import build_case
from incident_agent.report.schema import IncidentReport


def saved_runs(bench: Path) -> list[tuple[str, str, int, Path]]:
    """Every saved run file as (model, case, n, path), without the judge and failed files."""
    runs = bench / "runs"
    found = sorted(runs.glob("*/*/[0-9]*.json")) if runs.exists() else []
    return [(f.parent.parent.name, f.parent.name, int(f.stem), f) for f in found if f.name.count(".") == 1]


def page_dir(out: Path, model: str, case: str, n: int) -> Path:
    """Where the page of one run lives under the journey folder."""
    return out / "runs" / model / case / str(n)


def render_runs(
    bench: Path,
    out: Path,
    force: bool = False,
    say: Callable[[str], None] = print,
    only_case: str | None = None,
) -> tuple[int, int]:
    """Render the page of each saved run, skipping existing pages unless forced; returns (rendered, skipped)."""
    done = skipped = 0
    for model, case, n, path in saved_runs(bench):
        folder = page_dir(out, model, case, n)
        if only_case and case != only_case:
            continue
        if (folder / "report.html").exists() and not force:
            skipped += 1
            continue
        j = build_case(IncidentReport.from_dict(json.loads(path.read_text())), case)
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in j.files.items():
            (folder / name).write_text(text)
        done += 1
    say(f"run pages: {done} rendered, {skipped} already there")
    return done, skipped
