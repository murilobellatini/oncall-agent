"""CI, hooks, setup and skills call scripts/dev.sh instead of repeating commands (SPEC-v0.32.0 Y3)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = re.compile(r"pytest -q|ruff (check|format)|\bmypy\b|trace_report\.py|(?<![\w])run\.py")


def read(rel: str) -> str:
    """Return a repo file as text."""
    return (ROOT / rel).read_text()


def run_lines(text: str) -> list[str]:
    """Return the shell lines of the workflow `run:` steps (one-line form)."""
    return [ln.split("run:", 1)[1].strip() for ln in text.splitlines() if ln.strip().startswith("run:")]


def test_workflows_call_dev_sh() -> None:
    """AC-Y3.1: test, lint, types, traceability and scenario steps call dev.sh; none repeats the raw command."""
    ci, nightly = read(".github/workflows/ci.yml"), read(".github/workflows/nightly-run.yml")
    for needle in ("dev.sh test", "dev.sh check lint", "dev.sh check types", "dev.sh check trace"):
        assert needle in ci, needle
    assert "dev.sh run ${{ matrix.scenario }}" in nightly
    for line in run_lines(ci) + run_lines(nightly):
        if "dev.sh" not in line and "tests/e2e" not in line:
            assert not RAW.search(line), line


def test_hook_and_setup_call_dev_sh() -> None:
    """AC-Y3.2: the pre-push hook and setup.sh use dev.sh for the shared commands."""
    hook = read("scripts/hooks/pre-push")
    assert "dev.sh check lint" in hook and "dev.sh test" in hook
    assert ".venv/bin/ruff" not in hook and ".venv/bin/mypy" not in hook and "-m pytest" not in hook
    assert "scripts/dev.sh" in read("setup.sh") and "setup" in read("setup.sh")


def test_skills_and_agents_name_dev_sh() -> None:
    """AC-Y3.3: AGENTS.md and the hooks skill name dev.sh test and check, not the raw commands."""
    for rel in ("AGENTS.md", ".claude/skills/hooks/SKILL.md"):
        text = read(rel)
        assert "scripts/dev.sh test" in text, rel
        assert ".venv/bin/python -m pytest -q" not in text, rel
    assert "scripts/dev.sh check" in read(".claude/skills/hooks/SKILL.md")
