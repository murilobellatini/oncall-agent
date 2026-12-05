"""Templates: generated from report fields, no scenario text, resolved variant, panels (AC-JG1 to JG5, JR1, JR2, JR5, JS3)."""

import ast
import json
import re
from dataclasses import fields
from pathlib import Path

from incident_agent.journey.build import build_case
from incident_agent.journey.page import render_page
from incident_agent.report import palette
from incident_agent.report.schema import IncidentReport
from incident_agent.sim.scenarios import Scenario, scenarios

from .journey_cases import SAMPLE_WORDS, all_reports, made_up

ROOT = Path(__file__).resolve().parents[2]
JOURNEY = ROOT / "src" / "incident_agent" / "journey"


def test_made_up_scenario_shows_its_words_and_none_of_the_samples():
    """AC-JG1: other words in, other words out; the four outputs hold nothing of the sample."""
    j = build_case(made_up())
    text = " ".join(j.files.values())
    for word in ("ledger-api", "Raise the queue limit", "ledger-oncall"):
        assert word in text, word
    for word in SAMPLE_WORDS:
        assert word not in text, word


def test_templates_hold_no_scenario_text():
    """AC-JG1: the template code and assets hold none of the sample's words."""
    for path in [*JOURNEY.glob("*.py"), *(JOURNEY / "assets").glob("*")]:
        for word in SAMPLE_WORDS:
            assert word not in path.read_text(), (path.name, word)


def _report_attributes(path: Path) -> list[str]:
    """Every `r.<name>` a template module reads."""
    nodes = ast.walk(ast.parse(path.read_text()))
    return [
        n.attr for n in nodes if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "r"
    ]


def test_every_placeholder_is_a_schema_field():
    """AC-JG2: the templates read the report only through names the schema holds."""
    names = {f.name for f in fields(IncidentReport)} | {"to_dict"}
    for path in JOURNEY.glob("*.py"):
        assert set(_report_attributes(path)) <= names, path.name


def test_resolved_variant():
    """AC-JG3: status Resolved, nobody paged, the issue is created and the report links it."""
    j = build_case(made_up(paged=False))
    report = j.files["report.html"]
    assert "FIXED · RESOLVED" in report and "NOT FIXED" not in report
    assert "no human needed" in report and "Why a human is needed" not in report
    assert j.issue_no and f"#{j.issue_no}" in report and 'href="issue.html"' in report
    assert j.github.issues[0]["closed"] is True and not j.pager.pages


def test_escalated_top_card():
    """AC-JG4: status, severity word, root cause, who is paged, do this now, quick links, next update."""
    html = build_case(made_up()).files["report.html"]
    top = html.split('<div class="tk2')[1].split("</section>")[0]
    for part in (
        "NOT FIXED",
        "High",
        "ledger-api",
        "ledger-oncall, PD-1",
        "Raise the queue limit now.",
        "Open dashboard",
        "Next update 09:34",
    ):
        assert part in top, part


def test_new_scenario_needs_no_template_edit(monkeypatch):
    """AC-JG5: a scenario added only in scenarios.py (here at runtime) still gets all four outputs."""
    from incident_agent.journey import cases

    extra = Scenario("brand_new", "added in scenarios.py only", rollback_fails=True)
    monkeypatch.setattr(cases, "scenarios", lambda: {**scenarios(), "brand_new": extra})
    got = cases.build_all(offline=True)
    assert set(got["brand_new"].files) >= {"index.html", "report.html", "issue.html", "notify.html"}


def test_report_is_standalone_with_deck_colours():
    """AC-JR1: no network call, a Markdown view next to it, and the colours of palette.py."""
    for name, rep in all_reports().items():
        j = build_case(rep)
        html = j.files["report.html"]
        assert not re.search(r'(src|href)="https?:', html) and "fetch(" not in html, name
        assert "report.md" in j.files and j.files["report.md"].startswith("# ")
        for colour in (*palette.INK.values(), *palette.SOFT.values(), palette.NEUTRALS["bg"]):
            assert colour in html, (name, colour)


def test_links_open_a_panel_and_no_data_means_no_link():
    """AC-JR2: panels are in the page and closable; without metrics, blocker or version there is no such link."""
    full = build_case(made_up()).files["report.html"]
    assert 'data-open="dash"' in full and 'id="close"' in full and '"dash": {"url"' in full
    bare = made_up()
    bare.metrics, bare.root_cause = [], {**bare.root_cause, "version": ""}
    html = build_case(bare).files["report.html"]
    assert 'data-open="dash"' not in html and 'data-open="deploy"' not in html and 'data-open="lock"' not in html


def test_competitors_and_adr_are_not_named():
    """AC-JR5: no competitor and no ADR in any output of any case."""
    for name, rep in all_reports().items():
        text = " ".join(build_case(rep).files.values())
        assert not re.search(r"datadog|incident\.io|pagerduty|opsgenie|rootly|firehydrant|\bADR\b", text, re.I), name


def test_old_report_page_omits_what_it_cannot_show():
    """AC-JS3: a schema 2 report renders; severity, do-now, next update and blocker are not invented."""
    old = json.loads((ROOT / "tests" / "fixtures" / "report_schema2.json").read_text())
    html = render_page(IncidentReport.from_dict(old))
    for word in ("Do this now", "Next update", 'class="sevb', "Why a human is needed", 'data-open="lock"'):
        assert word not in html, word
    assert "NOT FIXED" in html


def test_report_page_shows_the_model_chip_at_the_top():
    """AC-DV8.6: the model that ran the case (report.meta.model) shows as a chip before the top card."""
    r = all_reports()["clean"]
    html = render_page(r)
    model = r.meta["model"]
    assert f"model {model}" in html and html.index("model-chip") < html.index('class="tk2')
