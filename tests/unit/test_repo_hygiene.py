"""Enforces CONSTITUTION.md mechanically: method length, file size, no secrets."""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = sorted((ROOT / "src").rglob("*.py"))
TRACKED_TEXT = [p for d in ("src", "tests", "docs", "specs") for p in (ROOT / d).rglob("*") if p.suffix in {".py", ".md", ".html"}]


def test_methods_under_70_lines():
    """Check that methods under 70 lines."""
    functions = [
        (path, node)
        for path in SRC
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    for path, node in functions:
        assert node.end_lineno - node.lineno + 1 < 70, f"{path.name}:{node.name} is too long"


def test_files_about_300_lines_or_less():
    """Check that files about 300 lines or less."""
    for path in SRC:
        assert len(path.read_text().splitlines()) <= 300, f"{path.name} exceeds 300 lines"


def test_no_api_keys_committed():
    """Check that no api keys committed."""
    for path in TRACKED_TEXT:
        assert not re.search(r"AIza[0-9A-Za-z_-]{20,}", path.read_text(errors="ignore")), f"key-like string in {path}"


def test_current_version_has_a_prd_and_changelog_entry():
    """Check that current version has a prd and changelog entry."""
    version = (ROOT / "VERSION").read_text().strip()
    assert (ROOT / "specs" / "releases" / f"PRD-v{version}.md").exists(), f"write specs/releases/PRD-v{version}.md first"
    assert f"## {version} " in (ROOT / "CHANGELOG.md").read_text(), "add a CHANGELOG entry"


def test_constitution_says_what_ci_enforces_and_stays_written() -> None:
    """The constitution is within 900 words and splits gates into enforced and written (AC-R4.3)."""
    text = (ROOT / "CONSTITUTION.md").read_text()
    assert len(text.split()) <= 900
    assert "check_spec_pair" in text and "Written rule" in text


def test_agent_is_done_at_a_queued_green_pr() -> None:
    """Constitution, board and close skills say it once; the board skill starts a fixer for needs-fix (AC-Q5.1, Q5.2)."""
    constitution = (ROOT / "CONSTITUTION.md").read_text()
    board = (ROOT / ".claude" / "skills" / "board" / "SKILL.md").read_text()
    close = (ROOT / ".claude" / "skills" / "close" / "SKILL.md").read_text()
    assert len(constitution.split()) <= 900
    for text in (constitution, board, close):
        assert "merge_queue" in text or "merge queue" in text.lower()
    assert "queued" in constitution and "need not" in constitution
    assert "needs-fix" in board and "--enqueue" in board
