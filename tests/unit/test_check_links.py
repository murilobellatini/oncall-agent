"""Links in issues and pull requests must be found and checked (no network)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("check_links", Path(__file__).parents[2] / "scripts" / "check_links.py")
assert spec and spec.loader
check_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_links)

BASE = "https://github.com/murilobellatini/oncall-agent"


def test_finds_file_links_with_branch_names_that_hold_slashes() -> None:
    text = f"See [skill]({BASE}/blob/fix/close-skill/.claude/skills/close/SKILL.md)."
    assert check_links.find_links(text) == ["fix/close-skill/.claude/skills/close/SKILL.md"]


def test_finds_issue_and_pull_links_once() -> None:
    text = f"{BASE}/issues/33 and {BASE}/pull/34 and {BASE}/issues/33"
    assert check_links.find_links(text) == [
        "repos/murilobellatini/oncall-agent/issues/33",
        "repos/murilobellatini/oncall-agent/issues/34",
    ]


def test_ignores_other_sites() -> None:
    assert check_links.find_links("https://example.com/blob/main/x.md") == []
