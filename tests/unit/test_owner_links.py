"""Owner checks carry a clickable link then (owner) (SPEC-v0.50.0 OL1)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "board"))
from sync_board import stuck_items  # noqa: E402

SKILLS = ["write-short", "issue", "close"]


def test_skills_name_the_rule():
    """AC-OL1.1: each skill says an owner item is a clickable link then (owner)."""
    for name in SKILLS:
        text = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text()
        assert "clickable link" in text and "(owner)" in text, name


def test_templates_name_the_rule():
    """AC-OL1.2: both templates say the same."""
    for path in [".github/ISSUE_TEMPLATE/backlog-request.yml", ".github/pull_request_template.md"]:
        text = (ROOT / path).read_text()
        assert "clickable link" in text and "(owner)" in text, path


def test_owner_item_needs_link():
    """AC-OL1.3: no link is stuck, a link then (owner) is not."""
    head = "**Check before closing**\n"
    assert stuck_items(head + "- [ ] Read it (owner)\n")
    assert not stuck_items(head + "- [ ] Read it: [file](https://github.com/x/y/blob/main/a.md) (owner)\n")
