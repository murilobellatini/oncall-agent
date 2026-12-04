"""CI costs few billed minutes: one job, nothing on drafts, no timers (SPEC-v0.51.0, no network, no cost)."""

import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("ci_cost", ROOT / "scripts" / "ci_cost.py")
assert spec and spec.loader
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

FLOWS = cc.load_workflows()
BUDGET = json.loads(cc.BUDGET.read_text())
CI = ROOT / ".github" / "workflows" / "ci.yml"


def steps(job: str = "ci") -> list[dict]:
    """Return the steps of a ci.yml job."""
    return FLOWS["ci"]["jobs"][job]["steps"]


def step_with(text: str) -> dict:
    """Return the ci.yml step whose run line holds `text`."""
    return next(s for s in steps() if text in s.get("run", ""))


def test_ci_is_one_job_skipped_for_drafts_and_heavy_checks_stay_off_prs() -> None:
    """AC-K1.1: one job, skipped for drafts; e2e, pip-audit and gitleaks run only off pull requests."""
    ci = FLOWS["ci"]
    assert list(ci["jobs"]) == ["ci"] and "pull_request" in cc.triggers(ci)
    assert cc.DRAFT_GUARD in ci["jobs"]["ci"]["if"]
    assert "schedule" not in cc.triggers(ci)
    for needle in ("pip-audit", "gitleaks"):
        assert step_with(needle)["if"] == "env.HEAVY == 'true'"
    assert "env.HEAVY != 'true'" in step_with("--ignore=tests/e2e")["if"]
    assert "playwright install" in step_with("playwright install")["run"]
    assert "HEAVY: ${{ github.event_name != 'pull_request' }}" in CI.read_text()


def test_pr_path_is_cheap_and_a_draft_costs_nothing() -> None:
    """AC-K1.2: every workflow on pull_request sums to 5 minutes or less; a draft PR path is 0."""
    assert cc.pr_path(FLOWS, BUDGET) <= 5
    assert cc.pr_path(FLOWS, BUDGET, draft=True) == 0


def test_text_edit_skips_install_lint_types_and_tests() -> None:
    """AC-K1.3: on an edited PR text the install, lint, types and test steps are skipped."""
    assert "CODE: ${{ github.event.action != 'edited' }}" in CI.read_text()
    for name in ("Install Python", "Install runtime", "Lint and format", "Types (mypy", "Tests, no network"):
        step = next(s for s in steps() if s["name"].startswith(name))
        assert "env.CODE == 'true'" in step["if"], name


def test_report_prints_triggers_jobs_minutes_and_pr() -> None:
    """AC-K2.1: the report has one row per workflow with triggers, jobs, billed minutes and the PR column."""
    text = cc.report(FLOWS, BUDGET)
    for name in FLOWS:
        assert any(line.startswith(name) for line in text.splitlines())
    assert "yes, ready only" in text and "PR path: " in text and "draft PR path: 0" in text


def test_the_repo_meets_the_budget() -> None:
    """AC-K2.2: the repo has no problem against the budget file."""
    assert cc.problems(FLOWS, BUDGET) == []


def test_missing_reason_missing_job_and_second_job_fail() -> None:
    """AC-K2.2: a PR workflow without a reason, a job missing in the budget or a second ci job fails."""
    no_reason = copy.deepcopy(BUDGET)
    del no_reason["workflows"]["ci"]["pull_request"]
    assert any("no reason" in p for p in cc.problems(FLOWS, no_reason))
    no_job = copy.deepcopy(BUDGET)
    no_job["workflows"]["ci"]["jobs"] = {}
    assert any("job ci missing" in p for p in cc.problems(FLOWS, no_job))
    flows = copy.deepcopy(FLOWS)
    flows["ci"]["jobs"]["extra"] = {"runs-on": "x"}
    big = copy.deepcopy(BUDGET)
    big["workflows"]["ci"]["jobs"]["extra"] = 4
    assert any("limit" in p for p in cc.problems(flows, big))
    flows["extra-flow"] = {"on": {"pull_request": None}, "jobs": {"a": {}}}
    assert any("extra-flow: workflow missing" in p for p in cc.problems(flows, BUDGET))


def test_a_schedule_is_refused_unless_allowed() -> None:
    """AC-K2.3: no workflow has a schedule; adding a cron fails, allowing it in the budget passes."""
    assert all("schedule" not in cc.triggers(wf) for wf in FLOWS.values())
    flows = copy.deepcopy(FLOWS)
    flows["nightly-run"][True]["schedule"] = [{"cron": "14 3 * * *"}]
    assert any("schedule" in p for p in cc.problems(flows, BUDGET))
    allowed = {**BUDGET, "allow_schedule": ["nightly-run"]}
    assert cc.problems(flows, allowed) == []


def test_folded_workflows_keep_their_scripts_and_flags() -> None:
    """AC-K3.1: ci.yml runs the folded scripts with the same flags; --draft only on drafts."""
    text = CI.read_text()
    for needle in (
        "check_open_items.py --text",
        "check_close_gate.py --text",
        "check_spec_pair.py $READY --text",
        "check_releases.py --base",
        "check_links.py --text",
        "check_commit_msg.py --text",
        "check_go_gate.py $DRAFT --text",
    ):
        assert needle in text, needle
    assert "DRAFT: ${{ github.event.pull_request.draft && '--draft' || '' }}" in text
    assert "READY: ${{ github.event.pull_request.draft && '' || '--ready' }}" in text
    assert not (ROOT / ".github/workflows/close-gate.yml").exists()
    issue = FLOWS["open-items"]
    assert cc.triggers(issue) == {"issues": {"types": ["edited"]}}
    assert "Check before closing" in issue["jobs"]["open-items"]["if"]


def test_nightly_is_paused_but_manual() -> None:
    """AC-K4.1: nightly-run keeps workflow_dispatch and has no schedule; one job loops the scenarios."""
    nightly = FLOWS["nightly-run"]
    assert "workflow_dispatch" in cc.triggers(nightly) and "schedule" not in cc.triggers(nightly)
    assert len(nightly["jobs"]) == 1


def test_dependabot_is_paused_with_both_ecosystems() -> None:
    """AC-K4.2: dependabot.yml keeps pip and github-actions with open-pull-requests-limit 0."""
    import yaml

    data = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text())
    eco = {u["package-ecosystem"]: u for u in data["updates"]}
    assert set(eco) == {"pip", "github-actions"}
    assert all(u["open-pull-requests-limit"] == 0 for u in eco.values())
