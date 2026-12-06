"""The nightly run is lean, scripted before real, and reports one Critical issue (fake gh, no network)."""

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
FLOW = (ROOT / ".github" / "workflows" / "nightly-run.yml").read_text()
sys.path.insert(0, str(ROOT / "scripts" / "ci"))
spec = importlib.util.spec_from_file_location("nightly_issue", ROOT / "scripts" / "ci" / "nightly_issue.py")
assert spec and spec.loader
ni = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ni)


def test_only_clean_runs() -> None:
    """AC-NR1.1: SCENARIOS lists clean only; the others are named as skipped."""
    assert re.search(r'^\s+SCENARIOS: "clean"', FLOW, re.M)
    assert "rollback_fails injection flaky_tools" in FLOW


def test_model_is_in_the_fallback_chain() -> None:
    """AC-NR1.2: the model set for the real run is one the client knows."""
    gemini = (ROOT / "src" / "incident_agent" / "llm" / "gemini.py").read_text()
    model = re.search(r"GEMINI_MODEL: (\S+)", FLOW)
    assert model and f'"{model.group(1)}"' in gemini


def test_real_run_comes_after_the_scripted_one() -> None:
    """AC-NR2.1: the scripted step is first and has no `continue-on-error`, so a failure skips the real step."""
    assert FLOW.index("Scripted run") < FLOW.index("Real LLM run")
    assert "continue-on-error" not in FLOW
    assert "--offline" in FLOW.split("Scripted run", 1)[1].split("- name:", 1)[0]


def test_each_run_is_compared_with_the_expected_outcome() -> None:
    """AC-NR2.2: both runs call check_run.py, which knows the expected outcome of clean."""
    assert FLOW.count("check_run.py") == 2
    assert '"clean": "RESOLVED"' in (ROOT / "scripts" / "checks" / "check_run.py").read_text()


class FakeGh:
    """Records the calls and answers the reads."""

    def __init__(self, open_issues: str = "[]") -> None:
        """`open_issues` is the JSON of the issue search."""
        self.open_issues, self.calls = open_issues, []

    def __call__(self, *args: str) -> str:
        """Record the call; answer canned output."""
        self.calls.append(args)
        if args[:2] == ("issue", "list"):
            return self.open_issues
        if args[:2] == ("issue", "create"):
            return "https://github.com/o/r/issues/300\n"
        if args[:2] == ("project", "item-add"):
            return '{"id":"I"}'
        if args[:2] == ("project", "view"):
            return '{"id":"P"}'
        if args[:2] == ("project", "field-list"):
            opts = lambda *n: [{"name": x, "id": x} for x in n]  # noqa: E731
            fields = [
                {"name": "Status", "id": "S", "options": opts("In Development", "Backlog")},
                {"name": "Priority", "id": "R", "options": opts("1 Critical", "2 High")},
                {"name": "Package", "id": "K", "options": opts("Delivery")},
            ]
            import json

            return json.dumps({"fields": fields})
        return ""


def test_first_failure_opens_one_critical_issue() -> None:
    """AC-NR3.1: emoji title, Critical, In Development, and the one-shot command in the body."""
    gh = FakeGh()
    ni.report(gh, "9", "https://x/run/9")
    create = next(c for c in gh.calls if c[:2] == ("issue", "create"))
    assert create[3].startswith("🔴") and ni.REPRODUCE in create[5]
    edits = [c for c in gh.calls if c[:2] == ("project", "item-edit")]
    assert {"In Development", "1 Critical"} <= {c[-1] for c in edits}


def test_second_failure_only_comments() -> None:
    """AC-NR3.2: an open nightly issue gets a comment and no new issue."""
    gh = FakeGh(f'[{{"number":300,"title":"{ni.TITLE}"}}]')
    ni.report(gh, "10", "https://x/run/10")
    assert any(c[:3] == ("issue", "comment", "300") for c in gh.calls)
    assert not any(c[:2] == ("issue", "create") for c in gh.calls)


def test_green_run_never_reports() -> None:
    """AC-NR3.3: the report step runs only on failure()."""
    step = FLOW.split("Failed: one Critical issue", 1)[1]
    assert "if: failure()" in step.split("run:", 1)[0]


def test_check_run_finds_the_report_the_offline_run_writes(tmp_path: Path) -> None:
    """AC-NR2.2: the workflow's offline command saves runs/clean-<time>/report.json and check_run.py accepts it."""
    import subprocess

    done = subprocess.run(
        [sys.executable, "run.py", "--scenario", "clean", "--offline"], cwd=ROOT, capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr
    cr_spec = importlib.util.spec_from_file_location("check_run", ROOT / "scripts" / "checks" / "check_run.py")
    assert cr_spec and cr_spec.loader
    cr = importlib.util.module_from_spec(cr_spec)
    cr_spec.loader.exec_module(cr)
    assert cr.latest_report("clean") is not None and cr.main("clean") == 0
    assert cr.main("clean", tmp_path) == 1  # no report in an empty folder fails, as before
