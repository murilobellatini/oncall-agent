"""A failed run on main opens one backlog card; no script calls `gh pr edit` (no network, fake gh)."""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("main_failure", ROOT / "scripts" / "ci" / "main_failure.py")
assert spec and spec.loader
mf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mf)

FIELDS = (
    '{"fields":[{"name":"Status","id":"S","options":[{"name":"Backlog","id":"sb"}]},'
    '{"name":"Priority","id":"P","options":[{"name":"2 High","id":"p2"}]},'
    '{"name":"Package","id":"K","options":[{"name":"Delivery","id":"kd"}]}]}'
)


class FakeGh:
    """Records every call; answers the few reads the script makes."""

    def __init__(self, existing: str = "[]") -> None:
        """`existing` is the JSON of the issue search result."""
        self.existing = existing
        self.calls: list[tuple] = []

    def __call__(self, *args: str) -> str:
        """Record the call and return canned output."""
        self.calls.append(args)
        if args[:2] == ("issue", "list"):
            return self.existing
        if args[:2] == ("issue", "create"):
            return "https://github.com/o/r/issues/200\n"
        if args[:2] == ("project", "item-add"):
            return '{"id":"ITEM"}'
        if args[:2] == ("project", "view"):
            return '{"id":"PID"}'
        if args[:2] == ("project", "field-list"):
            return FIELDS
        return ""


def test_failed_run_creates_one_card_with_link_priority_and_package() -> None:
    """AC-MF3.1: one issue with the run link, Priority 2 High, Package Delivery."""
    gh = FakeGh()
    out = mf.run(gh, "123", "https://github.com/o/r/actions/runs/123")
    create = next(c for c in gh.calls if c[:2] == ("issue", "create"))
    assert "123" in create[create.index("--title") + 1]
    assert "https://github.com/o/r/actions/runs/123" in create[create.index("--body") + 1]
    edits = [c for c in gh.calls if c[:2] == ("project", "item-edit")]
    assert {"p2", "kd", "sb"} <= {a for c in edits for a in c}
    assert "200" in out


def test_same_run_twice_creates_nothing() -> None:
    """AC-MF3.2: an issue already naming the run id stops the step."""
    gh = FakeGh(existing='[{"number":200,"title":"Main CI failed: run 123"}]')
    out = mf.run(gh, "123", "https://github.com/o/r/actions/runs/123")
    assert not any(c[:2] == ("issue", "create") for c in gh.calls)
    assert "#200" in out


def test_ci_step_runs_only_on_a_failed_push_to_main() -> None:
    """AC-MF3.3: the step needs failure() and a push event."""
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    step = ci.split("scripts/ci/main_failure.py")[0].rsplit("- name:", 1)[1]
    assert "failure()" in step and "github.event_name == 'push'" in step


def test_no_script_or_workflow_calls_gh_pr_edit() -> None:
    """AC-MF1.3: gh pr edit hits the projectCards error on gh 2.46."""
    files = [*ROOT.glob("scripts/**/*.py"), *ROOT.glob("scripts/**/*.sh"), *ROOT.glob(".github/**/*.yml")]
    bad = [str(f) for f in files if re.search(r"""pr["',\s]+edit|pr edit""", f.read_text())]
    assert bad == [] or bad == [str(Path(__file__))]


def test_issue_skill_says_browser_tests_run_after_the_merge() -> None:
    """AC-MF4.1: the issue skill tells that browser tests run only on main."""
    skill = (ROOT / ".claude/skills/issue/SKILL.md").read_text().lower()
    assert "browser tests run only after the merge" in skill


def test_phone_css_unsticks_the_model_column() -> None:
    """AC-MF2.1: under 700 px the model rows of the full table stack, so no column can cover another."""
    css = (ROOT / "docs/site/deck.css").read_text()
    last = css[css.rindex("@media(max-width:700px)") :]
    assert ".crow{grid-template-columns:1fr}" in last and ".mrow{grid-template-columns:24px 1fr 1fr}" in last


class StepGh(FakeGh):
    """FakeGh that also names the failed step of a run and lists open cards by title."""

    def __init__(self, step: str, existing: str = "[]") -> None:
        """`step` is the failing step name, '' when unknown."""
        super().__init__(existing)
        self.step = step

    def __call__(self, *args: str) -> str:
        """Answer the run view, else fall back to FakeGh."""
        if args[:2] == ("run", "view"):
            self.calls.append(args)
            return self.step + "\n"
        return super().__call__(*args)


def test_same_failed_step_with_an_open_card_only_comments() -> None:
    """AC-TK3.1: a second run failing at the same step adds a comment, no new issue."""
    gh = StepGh("Tag and release", '[{"number":149,"title":"Main CI failed: Tag and release"}]')
    out = mf.run(gh, "999", "https://x/runs/999")
    assert not any(c[:2] == ("issue", "create") for c in gh.calls)
    comment = next(c for c in gh.calls if c[:2] == ("issue", "comment"))
    assert "149" in comment and "https://x/runs/999" in " ".join(comment)
    assert "#149" in out


def test_new_failed_step_opens_one_card_named_by_the_step() -> None:
    """AC-TK3.2: no open card for the step: one card named by the step; unknown step keeps the run id name."""
    gh = StepGh("Tag and release")
    mf.run(gh, "999", "https://x/runs/999")
    create = next(c for c in gh.calls if c[:2] == ("issue", "create"))
    assert create[3] == "Main CI failed: Tag and release"
    gh = StepGh("")
    mf.run(gh, "999", "https://x/runs/999")
    assert next(c for c in gh.calls if c[:2] == ("issue", "create"))[3] == "Main CI failed: run 999"
