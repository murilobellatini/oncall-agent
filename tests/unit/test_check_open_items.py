"""A check fails open items that are neither ticked nor `(owner)` with a link (no network)."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "board"))


def load(name: str):  # type: ignore[no-untyped-def]
    """Import one script by file name."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "checks" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


import sync_board as close_gate  # noqa: E402

check = load("gates")

LINK = "[PR #75](https://github.com/murilobellatini/oncall-agent/pull/75)"


def body(*items: str) -> str:
    """Build an issue body with a Check before closing list."""
    return "Lead.\n\n**Check before closing**\n" + "\n".join(f"- {i}" for i in items) + "\n\nPRD line\n"


def test_open_item_without_owner_fails_and_is_named() -> None:
    """AC-O1.1: an open item without `(owner)` fails and the message names it."""
    bad = check.problems(61, body("[x] Done", "[ ] Agent thing"))
    assert len(bad) == 1 and "Agent thing" in bad[0] and "#61" in bad[0]


def test_owner_items_with_link_pass() -> None:
    """AC-O1.2: every open item marked `(owner)` with a link passes."""
    assert check.problems(61, body("[x] Done", f"[ ] Owner looks at {LINK} (owner)", "[ ] See #75 (owner)")) == []


def test_owner_item_without_link_fails() -> None:
    """AC-O1.3: an `(owner)` item with no link fails, the owner cannot find what to check."""
    assert close_gate.stuck_items(body("[ ] Owner thing (owner)")) == ["Owner thing (owner)"]


def test_ticked_and_no_section_pass() -> None:
    """AC-O1.4: ticked items and a body with no check list raise nothing."""
    assert check.problems(1, body("[x] One", "[x] Two")) == []
    assert check.problems(1, "Just a lead paragraph.") == []


def test_issues_come_from_the_pr_body_once() -> None:
    """AC-O2.1: the closed issues are read from the PR body, without repeats."""
    assert check.issue_numbers("Closes #65\nfixes #61, closes #65") == [65, 61]


def test_main_reads_issues_over_rest_and_exits_one(monkeypatch, capsys) -> None:  # type: ignore[no-untyped-def]
    """AC-O2.2: main fetches each issue over REST, prints the failing items and returns 1."""
    calls: list[str] = []

    def fake(number: int) -> str:
        """Return a canned issue body and record the call."""
        calls.append(f"repos/issues/{number}")
        return body("[ ] Stuck item") if number == 61 else body("[x] fine")

    monkeypatch.setattr(check, "issue_body", fake)
    assert check.open_main(["--text", "Closes #61 and closes #65"]) == 1
    assert "Stuck item" in capsys.readouterr().out and calls == ["repos/issues/61", "repos/issues/65"]
    assert check.open_main(["--issue", "65"]) == 0


def test_wiring_ci_hook_and_docs() -> None:
    """AC-O3.1: CI and pre-push run it, the rule is in the constitution and templates."""
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "pull_request:" in ci and "gates.py open --text" in ci
    issues = (ROOT / ".github/workflows/open-items.yml").read_text()
    assert "issues:" in issues and "gates.py open --issue" in issues
    assert "gates.py open" in (ROOT / "scripts/hooks/pre-push").read_text()
    assert "gates.py" in (ROOT / "CONSTITUTION.md").read_text()
    for path in (".github/pull_request_template.md", ".github/ISSUE_TEMPLATE/backlog-request.yml"):
        assert "(owner)" in (ROOT / path).read_text()
    assert "(owner)" in (ROOT / ".claude/skills/issue/SKILL.md").read_text()
