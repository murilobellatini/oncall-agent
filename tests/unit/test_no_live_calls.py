"""Tests never make a live model call: keys are removed and the network is blocked (AC-PP2, no network, no cost)."""

import os
import socket
import urllib.request
from pathlib import Path

import pytest

from incident_agent.llm.gemini import GeminiClient  # noqa: F401  (the real client exists; tests never call it)

ROOT = Path(__file__).parents[2]


def test_no_gemini_key_is_visible_to_a_test() -> None:
    """AC-PP2.1: every GEMINI_API_KEY variable is gone while a test runs."""
    assert not [n for n in os.environ if n.startswith("GEMINI_API_KEY")]


def test_a_connection_to_the_outside_fails_with_a_clear_message() -> None:
    """AC-PP2.2: a connection to a public host raises and says how to test offline."""
    with pytest.raises(RuntimeError, match="network is blocked in tests"), socket.socket() as s:
        s.connect(("203.0.113.9", 443))


def test_a_name_lookup_of_the_model_host_fails() -> None:
    """AC-PP2.3: the model API host cannot even be looked up, so no request leaves the machine."""
    with pytest.raises(RuntimeError, match="ScriptedLLM"):
        socket.getaddrinfo("generativelanguage.googleapis.com", 443)
    with pytest.raises(Exception, match="blocked|ScriptedLLM"):
        urllib.request.urlopen("https://generativelanguage.googleapis.com/", timeout=1)  # noqa: S310


def test_the_real_model_runs_only_in_the_nightly_workflow() -> None:
    """AC-PP2.4: no workflow but nightly-run.yml, and no hook, uses the key or runs a scenario without --offline."""
    assert "GEMINI_API_KEY" in (ROOT / ".github" / "workflows" / "nightly-run.yml").read_text()
    others = [p for p in (ROOT / ".github" / "workflows").glob("*.yml") if p.name != "nightly-run.yml"]
    for path in [*others, *(p for p in (ROOT / "scripts" / "hooks").iterdir() if p.is_file())]:
        text = path.read_text()
        assert "GEMINI" not in text, path
        assert not [ln for ln in text.splitlines() if "dev.sh run" in ln and "--offline" not in ln], path


def test_the_nightly_is_manual_or_scheduled_and_always_reports() -> None:
    """AC-PP4.1: the failure step has no schedule-only gate, so a hand run opens the issue too."""
    flow = (ROOT / ".github" / "workflows" / "nightly-run.yml").read_text()
    step = flow.split("Failed: one Critical issue", 1)[1]
    assert "if: failure()" in step and "github.event_name" not in flow
    assert "workflow_dispatch" in flow
    assert 'cron: "14 3 * * *"' in flow, "the nightly runs every night until the owner turns it off"


def test_the_nightly_procedure_is_written_and_linked() -> None:
    """AC-PP4.2: docs/nightly.md has the steps; AGENTS.md, the board skill and the issue link it."""
    doc = (ROOT / "docs" / "nightly.md").read_text()
    for word in ("When.", "If it fails", "Who reacts", "Re-run by hand", 'cron: "14 3 * * *"', "turns it off"):
        assert word in doc, word
    for path in ("AGENTS.md", ".claude/skills/board/SKILL.md", "scripts/ci/nightly_issue.py"):
        assert "docs/nightly.md" in (ROOT / path).read_text(), path


def test_critical_incidents_come_first() -> None:
    """AC-PP3.1: AGENTS.md and the board skill (step 0) say a Critical incident opened by CI is fixed first."""
    board = (ROOT / ".claude" / "skills" / "board" / "SKILL.md").read_text()
    assert "0. **Critical incidents first.**" in board and "before any other card" in board
    assert "Critical incident opened by CI" in (ROOT / "AGENTS.md").read_text()
