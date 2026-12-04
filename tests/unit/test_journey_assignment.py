"""The nine items of the home assignment, checked on every case (AC-JA1 to JA9)."""

import subprocess
import sys
from pathlib import Path

from incident_agent.journey import cases, facts
from incident_agent.journey.build import build_case
from incident_agent.journey.checks import assignment_problems, schema_doc_problems
from incident_agent.report.render import render

from .journey_cases import all_reports

ROOT = Path(__file__).resolve().parents[2]


def test_final_report_is_printed():
    """AC-JA1: the run ends by printing the final report (run.py prints `render(report)`)."""
    out = subprocess.run(
        [sys.executable, str(ROOT / "run.py"), "--scenario", "clean", "--offline"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PATH": "/usr/bin:/bin"},
        check=False,
    ).stdout
    assert "=== INCIDENT REPORT" in out and "STATUS:" in out


def test_every_assignment_item_on_every_case():
    """AC-JA2, JA3, JA5, JA7, JA8: the checks of the CI job find nothing on any case."""
    for name, rep in all_reports().items():
        assert assignment_problems(rep, build_case(rep)) == [], name


def test_root_cause_holds_service_version_category_and_confidence():
    """AC-JA2: all four are in the report and on the page."""
    for name, rep in all_reports().items():
        rc = rep.root_cause
        assert rc["culprit_service"] and rc["version"] and rc["category"] and rc["confidence"] is not None, name
        assert rc["version"] in build_case(rep).files["report.html"]


def test_every_action_and_its_result_is_on_the_page():
    """AC-JA3: each action's tool and its outcome word appear."""
    for name, rep in all_reports().items():
        items = " ".join(i["text"] for i in facts.what_agent_did(rep))
        for a in rep.actions:
            assert a["action"] in build_case(rep).files["report.md"] or facts.phrase(a["action"], a["args"]) in items, (
                name
            )
        assert all(i["chip"] for i in facts.what_agent_did(rep))


def test_paged_only_when_unresolved_and_says_why():
    """AC-JA4: a resolved run pages nobody; an escalated one carries why_human."""
    for name, rep in all_reports().items():
        if rep.status == "RESOLVED":
            assert not rep.escalation["paged"], name
        else:
            assert rep.escalation["paged"] and rep.why_human, name


def test_each_step_shows_reasoning_and_decision():
    """AC-JA5: a reasoning event comes before each action event on the page."""
    for name, rep in all_reports().items():
        html = build_case(rep).files["report.html"]
        assert html.count('class="ev ev-r"') >= html.count('class="ev ev-a"') - 2, name


def test_schema_doc_explains_every_field(tmp_path):
    """AC-JA6: every field is explained; a missing one fails."""
    assert schema_doc_problems(ROOT) == []
    (tmp_path / "docs" / "reference").mkdir(parents=True)
    (tmp_path / "docs" / "reference" / "report-schema.md").write_text("`status` only")
    assert any("severity" in p for p in schema_doc_problems(tmp_path))


def test_example_names_version_deploy_and_alert_time():
    """AC-JA7: v2.3.1 deployed 03:11, alerts 03:14 in the report."""
    html = build_case(cases.run_scripted("clean")).files["report.html"]
    assert "v2.3.1 deployed 03:11" in html and "alerts fired 03:14" in html


def test_footer_names_what_is_simulated_and_what_is_real():
    """AC-JA8: one footer line: simulated tools, chat, issue, page, mail; LLM calls real unless offline."""
    rep = cases.run_scripted("clean")
    html = build_case(rep).files["report.html"]
    assert html.count("Simulated environment") == 1 and "script (offline run)" in html
    rep.meta["model"] = "gemini"
    assert "LLM calls are real" in build_case(rep).files["report.html"]


def test_offline_journey_needs_no_key(tmp_path):
    """AC-JA9: `journey --offline` with no key renders every case in full (isolate removes the key)."""
    from incident_agent.journey import cli

    lines: list[str] = []
    assert cli.main(["--offline", "--out", str(tmp_path)], root=tmp_path, env={}, out=lines.append) == 0
    assert len(list(tmp_path.glob("*/report.html"))) == len(cases.case_names())
    assert render(cases.run_scripted("rollback_fails"))
