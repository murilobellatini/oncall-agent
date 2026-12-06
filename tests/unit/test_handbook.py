"""The presentation handbook: demo flows first, links alive, linked from run-it-yourself."""

import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs"
HANDBOOK = DOCS / "handbook.md"


def test_first_sections_are_the_two_demo_flows():
    """AC-HB1.1"""
    headings = re.findall(r"^## (.+)$", HANDBOOK.read_text(), re.M)
    assert headings[0] == "Contents"
    assert headings[1].startswith("1. Benchmark a scenario")
    assert headings[2].startswith("2. New scenario with a golden")


def test_relative_links_exist():
    """AC-HB1.2"""
    links = re.findall(r"\]\(([^)#\s]+)", HANDBOOK.read_text())
    local = [link for link in links if not link.startswith("http")]
    assert local
    assert [link for link in local if not (DOCS / link).exists()] == []


def test_run_it_yourself_links_the_handbook():
    """AC-HB1.3"""
    assert "](handbook.md)" in (DOCS / "run-it-yourself.md").read_text()
