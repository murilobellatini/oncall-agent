"""The Evaluation tab and the golden made from a run (SPEC-v0.67.0 BM4 and BM5.1, BM5.2)."""

import json
import re
from pathlib import Path

from incident_agent.evaluation.compare import golden_from
from incident_agent.journey import cases
from incident_agent.journey.checks import link_problems
from incident_agent.journey.samples import regen_golden
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.report.schema import IncidentReport

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "docs" / "live-runs" / "gemini-3.5-flash-lite" / "rollback_fails.json"


def page(case: str, r: IncidentReport | None = None) -> str:
    """The report page of a case."""
    from incident_agent.journey.build import build_case

    return build_case(r or cases.report_for(case), case).files["report.html"]


def test_two_tabs_on_every_case() -> None:
    """AC-BM4.1: a Report tab (default) and an Evaluation tab on every case; the page name does not change."""
    for name in cases.case_names():
        html = page(name)
        assert 'data-tab="report"' in html and 'data-tab="eval"' in html and 'id="tab-eval"' in html
        assert 'class="on" data-tab="report"' in html


def test_tab_with_golden_shows_result_run_and_golden() -> None:
    """AC-BM4.2: model, golden source and per metric result, run value and golden value."""
    r = IncidentReport.from_dict(json.loads(RUN.read_text()))
    html = page("rollback_fails", r)
    assert "gemini-3.5-flash-lite (live)" in html and "docs/golden/rollback_fails.json (scripted)" in html
    assert "forced by harness" in html and "paged by agent" in html and "FAIL" in html


def test_tab_without_golden_or_unapproved_says_so_and_shows_the_command() -> None:
    """AC-BM4.3: no approved golden, the run values and the golden command."""
    html = page("db_failover", cases.run_scripted("clean"))
    assert "No approved golden for db_failover" in html and "scripts/dev.sh golden db_failover --from" in html


def test_pages_pass_the_journey_checks() -> None:
    """AC-BM4.4: no broken relative link and no product or ADR name in the tab."""
    for name, j in cases.build_all().items():
        assert link_problems(j) == [], name
        tab = re.search(r'id="tab-eval".*?id="scrim"', j.files["report.html"], re.S)
        assert tab and not re.search(r"ADR|datadog|pagerduty|opsgenie|rootly", tab.group(0), re.I)


def test_golden_from_a_run_is_live_and_not_approved(tmp_path: Path) -> None:
    """AC-BM5.1: written with source live, from, model and approved false; the owner approves."""
    code, msg = golden_from("db_failover", RUN, tmp_path)
    g = json.loads((tmp_path / "db_failover.json").read_text())["meta"]["golden"]
    assert code == 0 and g == {"source": "live", "from": RUN.name, "model": "gemini-3.5-flash-lite", "approved": False}
    assert "owner" in msg


def test_existing_golden_is_not_overwritten(tmp_path: Path) -> None:
    """AC-BM5.2: refuses without --force; the scripted redo never overwrites a live golden."""
    golden_from("clean", RUN, tmp_path)
    assert golden_from("clean", RUN, tmp_path)[0] == 1 and golden_from("clean", RUN, tmp_path, True)[0] == 0
    before = (tmp_path / "clean.json").read_text()
    regen_golden(lambda n: ScriptedLLM(SCRIPTS[n]), tmp_path)
    assert (tmp_path / "clean.json").read_text() == before and (tmp_path / "rollback_fails.json").exists()
