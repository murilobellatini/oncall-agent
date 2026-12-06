"""The merge queue orders, merges and hands back PRs safely (no network, fake gh)."""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts" / "board"))
from sync_board import IN_DEVELOPMENT, SPEC_REVIEW  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "merge_queue", Path(__file__).parents[2] / "scripts" / "board/merge_queue.py"
)
assert spec and spec.loader
mq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mq)

GREEN = [{"status": "COMPLETED", "conclusion": "SUCCESS"}]
RED = [{"status": "COMPLETED", "conclusion": "FAILURE"}]
PENDING = [{"status": "IN_PROGRESS", "conclusion": ""}]


def pr(n: int, state: str = "CLEAN", checks: list | None = None, draft: bool = False, labels: tuple = ()) -> dict:
    """Build one PR as `gh pr list --json` returns it; it closes issue n+100."""
    return {
        "number": n,
        "title": f"feat: pr {n}",
        "isDraft": draft,
        "body": f"Closes #{n + 100}",
        "labels": [{"name": x} for x in labels],
        "mergeStateStatus": state,
        "statusCheckRollup": GREEN if checks is None else checks,
    }


class FakeGh:
    """Records every call; PRs and cards are plain data."""

    def __init__(self, prs: list, cards: dict | None = None, update_fails: set | None = None) -> None:
        """Cards default to In Development with no number for every PR."""
        self.prs = prs
        self.cards = cards if cards is not None else {p["number"] + 100: [IN_DEVELOPMENT, None] for p in prs}
        self.update_fails = update_fails or set()
        self.calls: list[tuple] = []

    def list_prs(self) -> list:
        """Return the open PRs."""
        return self.prs

    def cards_by_issue(self) -> dict:
        """Return {issue: (status, queue number or None)}."""
        return {k: tuple(v) for k, v in self.cards.items()}

    def set_queue(self, issue: int, number: int | None) -> None:
        """Record a queue number write."""
        self.calls.append(("set_queue", issue, number))
        self.cards[issue][1] = number

    def update_branch(self, n: int) -> bool:
        """Record the update; fail for the numbers in update_fails."""
        self.calls.append(("update", n))
        return n not in self.update_fails

    def merge(self, n: int) -> None:
        """Record a squash merge."""
        self.calls.append(("merge", n))

    def comment(self, n: int, text: str) -> None:
        """Record a comment."""
        self.calls.append(("comment", n, text))

    def label(self, n: int, name: str, add: bool = True) -> None:
        """Record a label change."""
        self.calls.append(("label", n, name, add))

    def sync(self) -> None:
        """Record the board sync."""
        self.calls.append(("sync",))

    def kinds(self) -> list[str]:
        """Return the call names in order."""
        return [c[0] for c in self.calls]


def test_only_ready_in_development_unlabelled_prs_are_eligible() -> None:
    """Drafts, other columns and needs-fix PRs stay out (AC-Q1.1)."""
    prs = [pr(1), pr(2, draft=True), pr(3), pr(4, labels=("needs-fix",)), pr(5)]
    cards = {
        101: [IN_DEVELOPMENT, None],
        102: [IN_DEVELOPMENT, None],
        103: [SPEC_REVIEW, None],
        104: [IN_DEVELOPMENT, None],
    }
    got = mq.eligible(prs, {k: tuple(v) for k, v in cards.items()})
    assert [p["number"] for p in got] == [1]


def test_unnumbered_prs_get_next_numbers_in_pr_order_and_keep_them() -> None:
    """New PRs get highest plus one; a numbered PR keeps its number (AC-Q1.2)."""
    gh = FakeGh(
        [pr(7, state="BEHIND", checks=PENDING), pr(5), pr(6)],
        cards={105: [IN_DEVELOPMENT, 4], 106: [IN_DEVELOPMENT, None], 107: [IN_DEVELOPMENT, None]},
    )
    mq.run(gh)
    assert ("set_queue", 106, 5) in gh.calls and ("set_queue", 107, 6) in gh.calls
    assert not any(c[:2] == ("set_queue", 105) for c in gh.calls)


def test_order_is_first_in_first_out() -> None:
    """The lowest Queue number goes first, whatever the PR number (AC-Q1.2)."""
    gh = FakeGh([pr(1), pr(2)], cards={101: [IN_DEVELOPMENT, 2], 102: [IN_DEVELOPMENT, 1]})
    mq.run(gh)
    assert ("merge", 2) in gh.calls and ("merge", 1) not in gh.calls


def test_enqueue_numbers_the_card_and_clears_needs_fix() -> None:
    """--enqueue gives the next number and removes the label (AC-Q1.3)."""
    gh = FakeGh([pr(3, labels=("needs-fix",)), pr(1)], cards={101: [IN_DEVELOPMENT, 7], 103: [IN_DEVELOPMENT, 2]})
    mq.enqueue(gh, 3)
    assert ("set_queue", 103, 8) in gh.calls and ("label", 3, "needs-fix", False) in gh.calls


def test_green_clean_pr_is_squash_merged_then_board_synced_and_run_ends() -> None:
    """One merge per run, then sync (AC-Q2.1, AC-Q2.4)."""
    gh = FakeGh([pr(1), pr(2)])
    mq.run(gh)
    assert gh.kinds().count("merge") == 1 and gh.kinds()[-1] == "sync"


def test_behind_pr_is_updated_and_run_ends() -> None:
    """A PR behind main gets update-branch, no merge (AC-Q2.2)."""
    gh = FakeGh([pr(1, state="BEHIND"), pr(2)])
    mq.run(gh)
    assert ("update", 1) in gh.calls and "merge" not in gh.kinds()


def test_pending_or_missing_checks_wait_without_skipping_ahead() -> None:
    """A waiting first PR blocks the line; nothing merges (AC-Q2.3)."""
    for checks in (PENDING, []):
        gh = FakeGh([pr(1, checks=checks), pr(2)])
        mq.run(gh)
        assert "merge" not in gh.kinds() and "update" not in gh.kinds()


def test_unknown_state_waits() -> None:
    """A state the queue does not know is never merged (AC-Q2.3)."""
    gh = FakeGh([pr(1, state="UNKNOWN")])
    mq.run(gh)
    assert "merge" not in gh.kinds()


def test_conflict_is_labelled_commented_once_and_skipped() -> None:
    """A conflict gets needs-fix and a comment; the next PR merges (AC-Q3.1)."""
    gh = FakeGh([pr(1, state="DIRTY"), pr(2)])
    mq.run(gh)
    assert ("label", 1, "needs-fix", True) in gh.calls
    assert (
        gh.kinds().count("comment") == 1 and "<!-- merge-queue -->" in next(c for c in gh.calls if c[0] == "comment")[2]
    )
    assert ("merge", 2) in gh.calls and ("merge", 1) not in gh.calls


def test_red_checks_are_handed_back_and_skipped() -> None:
    """Red checks get needs-fix too, never a merge (AC-Q3.1)."""
    gh = FakeGh([pr(1, checks=RED), pr(2)])
    mq.run(gh)
    assert ("label", 1, "needs-fix", True) in gh.calls and ("merge", 2) in gh.calls


def test_failed_update_is_handed_back_not_edited() -> None:
    """If update-branch fails the PR is handed back and the next one is taken (AC-Q3.1)."""
    gh = FakeGh([pr(1, state="BEHIND"), pr(2)], update_fails={1})
    mq.run(gh)
    assert ("label", 1, "needs-fix", True) in gh.calls and ("merge", 2) in gh.calls


def test_needs_fix_pr_is_skipped_without_second_comment() -> None:
    """A labelled PR is left alone (AC-Q3.2)."""
    gh = FakeGh([pr(1, state="DIRTY", labels=("needs-fix",)), pr(2)])
    mq.run(gh)
    assert "comment" not in gh.kinds() and ("merge", 2) in gh.calls


def test_run_prints_fix_lines_for_needs_fix_prs(capsys) -> None:  # type: ignore[no-untyped-def]
    """The run ends by listing PRs to fix, and --needs-fix gives their numbers (AC-Q3.3)."""
    gh = FakeGh([pr(1, state="DIRTY"), pr(2, labels=("needs-fix",))])
    out = "\n".join(mq.run(gh))
    assert "fix: #1" in out and "fix: #2" in out
    assert mq.needs_fix(FakeGh([pr(2, labels=("needs-fix",)), pr(1, labels=("needs-fix",)), pr(3)])) == [1, 2]


def test_two_changelog_prs_land_in_order() -> None:
    """Two green PRs: PR 1 merges, PR 2 is updated, then merges on the next runs (AC-Q2.6)."""
    gh = FakeGh([pr(1), pr(2)])
    mq.run(gh)
    gh.prs = [pr(2, state="BEHIND")]
    mq.run(gh)
    gh.prs = [pr(2)]
    mq.run(gh)
    assert [c for c in gh.calls if c[0] in ("merge", "update")] == [("merge", 1), ("update", 2), ("merge", 2)]


def test_dry_run_changes_nothing() -> None:
    """--dry-run prints a plan and makes no call that writes (AC-Q2.7)."""
    gh = FakeGh([pr(1, state="DIRTY"), pr(2)])
    lines = mq.run(gh, dry=True)
    assert lines and gh.calls == []


def test_missing_token_stops_with_one_line(monkeypatch, capsys) -> None:  # type: ignore[no-untyped-def]
    """No token means no merge and exit 1 (AC-Q2.5)."""
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setattr(mq, "have_gh_auth", lambda: False)
    assert mq.main([]) == 1
    assert "queue: no GitHub token" in capsys.readouterr().out


def test_gh_failure_exits_one_without_traceback(monkeypatch, capsys) -> None:  # type: ignore[no-untyped-def]
    """A failing gh call is one line and exit 1, nothing merged (AC-Q2.5)."""

    class Boom(FakeGh):
        """A gh that always fails."""

        def list_prs(self) -> list:
            """Fail like a bad credential."""
            raise mq.GhError("gh failed (exit 4): bad credentials")

    monkeypatch.setattr(mq, "have_gh_auth", lambda: True)
    monkeypatch.setattr(mq, "RealGh", lambda: Boom([]))
    assert mq.main([]) == 1
    assert "queue: gh failed (exit 4)" in capsys.readouterr().out


def test_checks_state_reads_runs_and_statuses() -> None:
    """Skipped and neutral count as green; one failure is red; empty is pending."""
    ok = [{"status": "COMPLETED", "conclusion": "SKIPPED"}, {"state": "SUCCESS"}]
    assert mq.checks_state(ok) == "green"
    assert mq.checks_state(ok + RED) == "red"
    assert mq.checks_state(ok + PENDING) == "pending"
    assert mq.checks_state([]) == "pending"


def test_cancelled_run_then_green_reads_green_and_own_check_is_ignored() -> None:
    """AC-K3.2: the newest run per check counts; the check running the queue step is not judged."""
    old = {"name": "ci", "conclusion": "CANCELLED", "completedAt": "2026-12-04T10:00:00Z"}
    new = {"name": "ci", "conclusion": "SUCCESS", "completedAt": "2026-12-04T10:05:00Z"}
    assert mq.checks_state([old, new]) == "green"
    assert mq.checks_state([new, old]) == "green"
    running = {"name": "ci", "status": "IN_PROGRESS", "conclusion": None}
    assert mq.checks_state([running]) == "pending"
    assert mq.checks_state([running], "ci") == "green"
    assert mq.checks_state([running, {"name": "x", "conclusion": "FAILURE"}], "ci") == "red"


def test_a_draft_with_no_checks_is_never_eligible() -> None:
    """AC-K3.2: drafts have no checks and are skipped by the queue."""
    cards = {5: (mq.IN_DEVELOPMENT, None)}
    draft = {"number": 1, "isDraft": True, "body": "Closes #5", "labels": [], "statusCheckRollup": []}
    assert mq.eligible([draft], cards) == []


def real_calls(add: bool) -> list[tuple]:
    """Run RealGh.label with a recording gh and return the calls."""
    calls: list[tuple] = []
    real = mq.RealGh()
    real.gh = lambda *a: calls.append(a) or ""  # type: ignore[method-assign]
    real.label(7, "needs-fix", add)
    return calls


def test_label_add_uses_the_rest_api_not_pr_edit() -> None:
    """AC-MF1.1: adding needs-fix is a POST to the issue labels, never `gh pr edit`."""
    calls = real_calls(True)
    assert not any(c[:2] == ("pr", "edit") for c in calls)
    post = next(c for c in calls if c[0] == "api")
    assert "POST" in post and "repos/{owner}/{repo}/issues/7/labels" in post and "labels[]=needs-fix" in post


def test_label_remove_uses_the_rest_api_delete() -> None:
    """AC-MF1.2: removing needs-fix is a DELETE on that label."""
    calls = real_calls(False)
    assert calls == [("api", "-X", "DELETE", "repos/{owner}/{repo}/issues/7/labels/needs-fix")]
