"""Checks the journey mock: short issue text and a sticky steps legend."""

import re
from pathlib import Path

MOCK = Path(__file__).resolve().parents[2] / "docs" / "site" / "mocks" / "journey"


def paragraphs(html: str) -> list[str]:
    """Return the plain text of each paragraph in the issue body."""
    return [re.sub(r"<[^>]+>", "", p).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", html, re.S)]


def test_issue_text_is_short() -> None:
    """AC-JW5.1: description and What happened are short, one paragraph each."""
    html = (MOCK / "issue.html").read_text()
    assert "<h2>What happened</h2>" in html
    body = html.split("<h2>What happened</h2>")[1].split("<h2>")[0]
    happened = paragraphs(body)[0]
    lead = paragraphs(html.split('<div class="bd">')[1])[0]
    assert happened.startswith("v2.3.1 went out at 03:11.")
    assert len(happened.split()) <= 40
    assert len(lead.split()) <= 30


def test_legend_is_sticky() -> None:
    """AC-JL1.1: the legend is pinned with a solid background."""
    html = (MOCK / "report.html").read_text()
    rule = re.search(r"details\.all>\.lg\{([^}]*)\}", html).group(1)
    assert "position:sticky" in rule and "top:0" in rule and "background:#fff" in rule


def test_step_events_read_reasoning_action_observation() -> None:
    """AC-EV2.1: in each mock step, event rows run reasoning, action, observation with rising offsets."""
    html = (MOCK / "report.html").read_text()
    rows = re.findall(r'<li class="(?:obs|guard) [^"]*">(.*?)</li>', html, re.S)
    assert len(rows) == 11
    for row in rows:
        kinds = re.findall(r'class="ev ev-([rgao])"', row)
        offs = [int(m) * 60 + int(x) for m, x in re.findall(r'class="ts"[^>]*>\+(\d+):(\d+)<', row)]
        assert offs == sorted(offs) and len(set(offs)) == len(offs)
        order = "".join(kinds).replace("g", "")
        assert re.fullmatch(r"r?a+o*", order), order
