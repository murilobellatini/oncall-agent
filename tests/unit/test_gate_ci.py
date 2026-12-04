"""The close gate runs on pull requests and idle workflows end early (no network, no cost)."""

import importlib.util
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
FLOWS = ROOT / ".github" / "workflows"


def load(name: str):  # type: ignore[no-untyped-def]
    """Import one script by file name."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = load("check_close_gate")
pre = load("precheck")


def test_gate_checks_only_the_issues_the_pr_closes() -> None:
    """AC-X1.1: with a PR body, only the cards of the issues it closes are checked."""
    cards = [{"number": n} for n in (2, 65, 70)]
    assert [c["number"] for c in gate.scoped(cards, "Lead.\n\nCloses #65, fixes #70")] == [65, 70]
    assert gate.scoped(cards, "No issue here") == []


def test_close_gate_workflow_runs_on_pull_requests_with_the_board_token() -> None:
    """AC-X1.2: the close gate is a CI check on pull requests, skipped with a notice when the token is missing."""
    text = (FLOWS / "close-gate.yml").read_text()
    assert "pull_request:" in text and "scripts/check_close_gate.py --text" in text
    assert "secrets.BOARD_TOKEN" in text and "::notice::" in text


def pr(n: int, draft: bool = False, labels: tuple = ()) -> dict:
    """Build a REST pull request."""
    return {"number": n, "draft": draft, "labels": [{"name": x} for x in labels]}


def test_no_ready_pr_and_no_pending_card_means_idle() -> None:
    """AC-X2.1: drafts and needs-fix PRs are not ready; with nothing pending the verdict is idle."""
    ready = pre.ready_prs([pr(1, draft=True), pr(2, labels=("needs-fix",))])
    assert ready == []
    assert pre.decide("queue", ready, [], [])[0] is False
    assert pre.decide("sync", ready, [], [])[0] is False


def test_a_ready_pr_means_work() -> None:
    """AC-X2.2: an open ready PR starts the queue and the sync."""
    ready = pre.ready_prs([pr(1, draft=True), pr(3)])
    assert ready == [3] and pre.decide("queue", ready, [], [])[0] and pre.decide("sync", ready, [], [])[0]


def test_sync_works_for_a_recent_merge_or_a_done_card_with_an_open_issue() -> None:
    """AC-X2.3: the sync has work after a recent merge or when a Done card's issue is still open; the queue does not."""
    now = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)
    closed = [
        {"number": 9, "merged_at": "2026-12-04T11:00:00Z"},
        {"number": 8, "merged_at": "2026-12-03T11:00:00Z"},
        {"number": 7, "merged_at": None},
    ]
    merged = pre.merged_since(closed, now)
    assert merged == [9]
    assert pre.decide("sync", [], merged, [])[0] and not pre.decide("queue", [], merged, [])[0]
    assert pre.done_but_open([5, 6], [6, 7]) == [6]
    assert pre.decide("sync", [], [], [6])[0]


def test_a_failed_precheck_runs_the_job_anyway(monkeypatch, capsys) -> None:  # type: ignore[no-untyped-def]
    """AC-X2.4: when the precheck cannot read GitHub, the job runs, nothing is skipped by mistake."""

    def boom(mode: str):  # type: ignore[no-untyped-def]
        """Fail like a broken gh call."""
        raise KeyError("x")

    monkeypatch.setattr(pre, "fetch", boom)
    assert pre.main(["queue"]) == 0
    assert capsys.readouterr().out.startswith("work: precheck failed")


def test_queue_and_sync_end_right_after_the_cheap_check_and_the_timer_is_hourly() -> None:
    """AC-X3.1: merge-queue.yml runs the precheck first, gates the later steps on it, and runs hourly."""
    text = (FLOWS / "merge-queue.yml").read_text()
    assert (
        text.index("scripts/precheck.py") < text.index("scripts/merge_queue.py") < text.index("scripts/sync_board.py")
    )
    assert text.count("steps.pre.outputs.work != 'false'") == 2
    cron = re.search(r'cron: "(\S+) (\S+) ', text)
    assert cron and cron.group(2) == "*" and "*/15" not in text


def test_ci_cancels_old_runs_and_skips_heavy_jobs_on_text_edits() -> None:
    """AC-X3.2: ci.yml cancels superseded runs; tests, lint, types, scans and e2e skip description edits."""
    text = (FLOWS / "ci.yml").read_text()
    assert "cancel-in-progress: true" in text
    assert text.count("github.event.action != 'edited'") == 6
