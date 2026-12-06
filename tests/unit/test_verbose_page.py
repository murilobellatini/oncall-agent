"""The report page of a verbose run lists every field, collapsed, with raw links (SPEC-v0.81.0 VB3)."""

import json
import re

from incident_agent.journey.page import render_page
from incident_agent.report.schema import IncidentReport

from .verbose_util import ROOT, folder, run_py


def test_every_field_in_a_closed_block(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB3.1: one closed details per key of the report JSON."""
    run_py(tmp_path, monkeypatch, capsys, "--offline")
    f = folder(tmp_path)
    keys = list(json.loads((f / "report.json").read_text()))
    html = (f / "report.html").read_text()
    assert re.findall(r'<details class="fld"><summary><b>([^<]+)</b>', html) == keys


def test_links_to_the_raw_files(tmp_path, monkeypatch, capsys) -> None:
    """AC-VB3.2: links to report.json and verbose.json, and both files are next to the page."""
    run_py(tmp_path, monkeypatch, capsys, "--offline")
    f = folder(tmp_path)
    html = (f / "report.html").read_text()
    for name in ("report.json", "verbose.json"):
        assert f'href="{name}"' in html and (f / name).exists()


def test_old_schema_report_renders() -> None:
    """AC-VB3.3: a schema 2 report renders and lists the keys it has."""
    r = IncidentReport.from_dict(json.loads((ROOT / "tests" / "fixtures" / "report_schema2.json").read_text()))
    html = render_page(r, raw_files=["report.json"])
    assert len(re.findall(r'<details class="fld">', html)) == len(r.to_dict())
    assert "verbose.json" not in html
