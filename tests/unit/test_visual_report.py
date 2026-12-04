"""Visual incident report (#76): HTML and Markdown built by the harness from the finished report."""

import json
import re
from dataclasses import replace
from pathlib import Path

import pytest

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.report import palette
from incident_agent.report.export import save_report
from incident_agent.report.markdown import render_markdown
from incident_agent.report.page import ENDPOINTS, build_page
from incident_agent.report.schema import SUBMIT_REPORT_SPEC, IncidentReport
from incident_agent.report.web import render_html
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World
from incident_agent.tools.registry import TOOLS

ROOT = Path(__file__).resolve().parents[2]
NAMES = ["clean", "rollback_fails", "injection", "flaky_tools"]
TAG = re.compile(r"<[^>]+>")


def make(name: str) -> tuple[IncidentReport, World]:
    """Run one scenario with the scripted model and return its report and world."""
    world = World(scenarios()[name])
    return Agent(world, ScriptedLLM(SCRIPTS[name]), out=lambda _: None).run(), world


def text_of(html: str) -> str:
    """The visible text of a page: tags removed, entities decoded."""
    import html as h

    return h.unescape(TAG.sub(" ", re.sub(r"<style.*?</style>", "", html, flags=re.S)))


def test_palette_has_one_colour_per_meaning():
    """AC-V1.1: six meanings, one value each; step types map to meanings, failures and denials are red."""
    assert set(palette.COLOURS) == {"failure", "guard", "success", "reasoning", "action", "observation"}
    assert len(set(palette.COLOURS.values())) == 6
    assert palette.STEP_MEANING == {
        "reasoning": "reasoning",
        "action": "action",
        "observation": "observation",
        "guard_decision": "guard",
    }
    assert palette.step_meaning({"type": "observation", "text": "ERROR boom"}) == "failure"
    assert palette.step_meaning({"type": "observation", "text": "verify healthy=False {}"}) == "failure"
    assert palette.step_meaning({"type": "guard_decision", "text": "denied restart_service (x)"}) == "failure"
    assert palette.step_meaning({"type": "guard_decision", "text": "allowed restart_service (x)"}) == "guard"
    assert palette.step_meaning({"type": "reasoning", "text": "think"}) == "reasoning"


def test_deck_shares_the_palette():
    """AC-V1.2: the deck's colour variables equal the palette values (one source, no copy)."""
    css = (ROOT / "docs" / "site" / "slides.css").read_text()
    root = re.search(r":root\{([^}]*)\}", css).group(1)
    for var, meaning in palette.DECK_VARS.items():
        assert re.search(rf"{var}:{palette.COLOURS[meaning]}\b", root, re.I), var


def test_html_colours_come_from_the_palette():
    """AC-V1.3: the HTML has only palette colours, as CSS variables."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    assert not re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", re.sub(r":root\{[^}]*\}", "", html))
    root = re.search(r":root\{([^}]*)\}", html).group(1)
    allowed = {v.lower() for d in (palette.COLOURS, palette.NEUTRALS, palette.INK, palette.SOFT) for v in d.values()}
    assert {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", root)} <= allowed
    assert "var(--failure)" in html and "--failure:" in root and "--failure-ink:" in root


@pytest.mark.parametrize("name", NAMES)
def test_html_is_standalone(name):
    """AC-V2.1: one file, no script, no external link, no image file."""
    html = render_html(make(name)[0])
    assert html.startswith("<!doctype html>")
    assert not re.search(r"<script|<img|<link|https?://|src=", html, re.I)


@pytest.mark.parametrize("name,colour", [("clean", "success"), ("rollback_fails", "failure")])
def test_briefing_equals_report_fields(name, colour):
    """AC-V2.2: badge, culprit, category, confidence and summary equal the fields and come first."""
    rep, _ = make(name)
    html = render_html(rep)
    assert re.search(rf'<div class="hero m-{colour}"><div class="top"><span class="badge">.*?{rep.status}</span>', html)
    text = text_of(html)
    rc = rep.root_cause
    for value in (rc["culprit_service"], rc["category"].replace("_", " "), f"{rc['confidence']:.2f}", rep.summary):
        assert value in text
    assert text.index(rep.status) < text.index(rc["culprit_service"]) < text.index("YOUR NEXT STEPS")


def test_html_escapes_model_text():
    """AC-V2.3: HTML in a model value is escaped, never live."""
    rep, _ = make("clean")
    rep = replace(
        rep, summary="<script>alert(1)</script>", follow_ups=[{"item": "<b>x</b>", "owner": "o", "priority": "P1"}]
    )
    html = render_html(rep)
    assert "<script" not in html and "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "<b>x</b>" not in html


def test_metric_bars_match_report_metrics():
    """AC-V2.4: one bar per alert metric with peak, now and limit equal to `metrics`; over its limit is red."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    assert html.count('<div class="bar">') == len(rep.metrics) == 4
    for m, row in zip(rep.metrics, re.findall(r'<div class="bar">(.*?)</div></div>', html, re.S), strict=True):
        text = text_of(row)
        for key in ("peak", "after", "slo"):
            assert str(m[key]) in text
        assert f'now m-{"failure" if m["after"] > m["slo"] else "success"}"' in row
    ok = render_html(make("clean")[0])
    assert "now m-failure" not in ok and ok.count("now m-success") == 4


def test_old_metrics_table_stays_in_markdown():
    """AC-V2.4: the Markdown view keeps the table with baseline, peak, SLO and after action."""
    md = render_markdown(make("rollback_fails")[0])
    assert "| Metric | Baseline | Peak | SLO | After action |" in md


def test_bullets_equal_fields():
    """AC-V3.1: action, verification, ruled out, residual risk and follow-ups equal the fields; none when empty."""
    rep, _ = make("rollback_fails")
    text = text_of(render_html(rep))
    for title in ("Action taken", "Verification", "Ruled out", "Residual risk", "YOUR NEXT STEPS"):
        assert title in text
    for a in rep.actions:
        assert f"{a['action']}" in text and a["outcome"] in text
    for r in rep.ruled_out:
        assert r["hypothesis"] in text and r["why"] in text
    for r in rep.residual_risk:
        assert r in text
    for f in rep.follow_ups:
        assert f["item"] in text and f["owner"] in text and f["priority"] in text
    assert "not healthy" in text
    empty = text_of(render_html(replace(rep, ruled_out=[], residual_risk=[], follow_ups=[])))
    assert empty.count("none") >= 3


def test_step_audit_is_closed_ordered_and_coloured():
    """AC-V3.2: a closed details lists every step in order; failures and denials are red."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    assert re.search(r"<details>\s*<summary>", html) and "<details open" not in html
    items = re.findall(r'<div class="step m-([a-z]+)"><b>(\d+|final) ', html)
    assert len(items) == len(rep.steps)
    assert [i[1] for i in items] == [str(s["n"]) for s in rep.steps]
    assert [i[0] for i in items] == [palette.step_meaning(s) for s in rep.steps]
    assert "failure" in {i[0] for i in items} and "guard" in {i[0] for i in items}
    for s in rep.steps:
        assert s["category"].replace("_", " ") in text_of(html)


def test_old_report_still_renders():
    """AC-V3.3: a report without steps or metrics renders, with no audit and no table."""
    old = json.loads((ROOT / "docs" / "sample-runs" / "clean.json").read_text())
    for key in ("steps", "metrics"):
        old.pop(key, None)
    rep = IncidentReport.from_dict(old)
    html = render_html(rep)
    assert "All steps" not in html and "PEAK VS LIMIT" not in html and rep.summary in text_of(html)
    assert render_markdown(rep).startswith("# ")


@pytest.mark.parametrize("name", NAMES)
def test_markdown_matches_html(name):
    """AC-V4.1: same values, same order, no HTML tags."""
    rep, _ = make(name)
    md = render_markdown(rep)
    assert not re.search(r"</?(div|span|details|table|b|script)\b", md)
    rc = rep.root_cause
    order = [rep.status, rc["culprit_service"], f"{rc['confidence']:.2f}", rep.summary, "Action taken", "Follow-ups"]
    pos = [md.index(v) for v in order]
    assert pos == sorted(pos)
    for m in rep.metrics:
        assert f"| {m['service']} {m['metric']} | {m['baseline']} | {m['peak']} | {m['slo']} | {m['after']} |" in md
    for s in rep.steps:
        assert s["text"] in md


def test_page_card_has_all_to_act():
    """AC-V5.1: id, team, page id, reason, links, endpoints, metrics snapshot and HTML preview equal the report."""
    rep, _ = make("rollback_fails")
    card = build_page(rep)
    esc = rep.escalation
    assert card["incident_id"] == rep.incident_id and card["team"] == esc["team"]
    assert card["page_id"] == esc["page_id"] and card["reason"] == esc["reason"]
    assert card["report"] == f"{rep.incident_id}.html" and card["report_md"] == f"{rep.incident_id}.md"
    assert card["metrics"] == rep.metrics
    assert card["preview"] in render_html(rep) and card["summary"] == rep.summary


def test_card_sits_on_the_recipient_record():
    """AC-V5.2: a paged run has the card on the sim page record; an unpaged run has none."""
    rep, world = make("rollback_fails")
    assert world.pages[0]["card"] == build_page(rep)
    clean, cw = make("clean")
    assert clean.escalation["paged"] is False and not cw.pages


def test_endpoints_are_real_read_tools():
    """AC-V5.3: every endpoint is sim://<tool> for a read tool in the registry."""
    card = build_page(make("rollback_fails")[0])
    assert card["endpoints"] == [f"sim://{t}" for t in ENDPOINTS]
    assert all(t in TOOLS and t.startswith("get_") for t in ENDPOINTS)


def test_model_schema_has_no_html_fields():
    """AC-V6.1: the model's submit_report has no HTML, style or colour field."""
    dump = json.dumps(SUBMIT_REPORT_SPEC).lower()
    assert not any(w in dump for w in ("html", "style", "colour", "color", "css"))


@pytest.mark.parametrize("name", NAMES)
def test_no_value_lost(name):
    """AC-V6.2: summary, culprit, steps and follow-ups of every scenario are in the HTML."""
    rep, _ = make(name)
    text = " ".join(text_of(render_html(rep)).split())
    for value in [rep.summary, rep.root_cause["culprit_service"]] + [s["text"] for s in rep.steps]:
        assert " ".join(value.split()) in text
    for f in rep.follow_ups:
        assert f["item"] in text


def test_save_report_writes_three_files(tmp_path):
    """AC-V6.3: json, html and md share a base name; run.py uses save_report."""
    rep, _ = make("clean")
    paths = save_report(rep, tmp_path / "run", rep.incident_id)
    assert [p.name for p in paths] == [f"{rep.incident_id}{e}" for e in (".json", ".html", ".md")]
    assert json.loads(paths[0].read_text())["incident_id"] == rep.incident_id
    assert paths[1].read_text() == render_html(rep) and paths[2].read_text() == render_markdown(rep)
    assert "save_report" in (ROOT / "run.py").read_text()
    card = build_page(make("rollback_fails")[0])
    assert (paths[1].parent / card["report"]).exists() and (paths[1].parent / card["report_md"]).exists()


def test_metrics_use_real_sim_values():
    """AC-V7.1: four alert metrics with baseline and peak from the sim data, the SLO and the final value."""
    rep, world = make("rollback_fails")
    first = rep.metrics[0]
    assert (first["service"], first["metric"]) == ("payment-service", "p99_latency_ms")
    assert (first["baseline"], first["peak"], first["slo"]) == (480, 2400, 600)
    assert first["after"] == world.value("payment-service", "p99_latency_ms") and first["after"] > 600
    assert [m["after"] <= m["slo"] for m in make("clean")[0].metrics] == [True] * 4


def test_old_fields_unchanged():
    """AC-V7.2: the old report fields are all still there; metrics is only added."""
    rep = make("clean")[0].to_dict()
    old = ["incident_id", "status", "summary", "root_cause", "evidence", "timeline"]
    old += ["actions", "ruled_out", "residual_risk", "follow_ups", "escalation", "meta", "steps"]
    assert set(rep) == set(old) | {"metrics", "severity", "do_now", "why_human", "next_update", "blocker"}


# ---- v0.34.0: visual-first page (#76) ----------------------------------------------------------------------------


def test_hero_has_badge_headline_line_and_buttons():
    """AC-RV1.1: the hero shows the badge, a headline and one line from the run, and the link buttons."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    hero = re.search(r'<div class="hero.*?</div></div>', html, re.S).group(0)
    assert "ESCALATED" in hero and "Bad deploy in fraud-detection-service" in text_of(hero)
    assert "Rollback deployment failed. Restart service done. Health not confirmed." in text_of(hero)
    assert f"{rep.escalation['team'].capitalize()} paged" in text_of(hero)
    assert hero.count('<a class="btn') == len(ENDPOINTS) + 1
    assert "Rollback deployment done. Health confirmed." in text_of(render_html(make("clean")[0]))


def test_four_tiles_in_order():
    """AC-RV1.2: tiles Cause, Impact, Agent did and Now, each from the report fields."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    labels = re.findall(r'<div class="n">([A-Z ]+)</div>', html)
    assert labels == ["CAUSE", "IMPACT", "AGENT DID", "NOW"]
    tiles = text_of(html[html.index('class="flow"') : html.index('class="row')])
    for value in (rep.root_cause["culprit_service"], "Bad deploy", rep.escalation["team"], rep.escalation["page_id"]):
        assert value in tiles
    assert "2 x rollback deployment" in tiles and "restart service" in tiles
    assert "Resolved" in text_of(render_html(make("clean")[0]))


def test_next_steps_are_the_follow_ups_with_links():
    """AC-RV1.3: one item per follow-up with its priority, owner and a link button to a sim read tool."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    box = html[html.index("YOUR NEXT STEPS") : html.index("PEAK VS LIMIT")]
    todos = re.findall(r'<div class="todo">(.*?)</a></div>', box, re.S)
    assert len(todos) == len(rep.follow_ups)
    for f, todo in zip(sorted(rep.follow_ups, key=lambda f: f["priority"]), todos, strict=True):
        assert f["priority"] in todo and f["item"] in todo and f["owner"] in todo
        tool = re.search(r'href="sim://(\w+)"', todo).group(1)
        assert tool in ENDPOINTS and tool in TOOLS


def test_every_link_is_a_sim_endpoint_or_a_sibling_file():
    """AC-RV1.4: each href is sim://<read tool> or the report's own .md file; nothing else."""
    rep, _ = make("rollback_fails")
    hrefs = re.findall(r'href="([^"#][^"]*)"', render_html(rep))
    assert hrefs
    for h in hrefs:
        assert h == f"{rep.incident_id}.md" or (h.startswith("sim://") and h[6:] in TOOLS and h[6:].startswith("get_"))


def test_bars_use_sim_numbers_not_the_mock():
    """AC-RV1.5: peak and limit bars take baseline, peak and SLO from the sim data; the limit sits at SLO over scale."""
    from incident_agent.sim.data import SERIES, SLO

    rep, _ = make("rollback_fails")
    html = render_html(rep)
    for (svc, metric), slo in SLO.items():
        peak = SERIES[(svc, metric)][1]
        assert f"left:{round(100 * slo / max(peak, slo), 1)}%" in html
    assert "left:25.0%" in html and "peak 2400 ms" in html and "limit 600 ms" in html
    assert "peak 96% " in html and "limit 70%" in html


def test_closed_folds_hold_evidence_ruled_out_and_steps():
    """AC-RV1.6: Evidence, Ruled out and All steps are closed sections with every item of the report."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    assert "<details open" not in html
    for title in ("Evidence", "Ruled out", f"All steps ({len(rep.steps)})"):
        assert re.search(rf"<details><summary>(<svg.*?</svg>){re.escape(title)}</summary>", html)
    text = text_of(html)
    for e in rep.evidence:
        assert e["finding"] in text
    for x in rep.ruled_out:
        assert x["why"] in text


def test_no_emoji_and_no_sample_text():
    """AC-RV1.7: icons are inline SVG, no emoji; a made-up run shows its own words, none of the mock's."""
    rep, _ = make("rollback_fails")
    html = render_html(rep)
    assert "<svg" in html and not re.search("[\U0001f300-\U0001faff☀-➿]", html)
    other = replace(
        rep,
        root_cause={**rep.root_cause, "culprit_service": "zeta-service", "category": "config_change"},
        escalation={"paged": True, "team": "zeta-oncall", "page_id": "PD-1", "reason": "x"},
        follow_ups=[{"item": "Rotate the zeta key", "owner": "zed", "priority": "P2"}],
        actions=[],
        metrics=[],
    )
    text = text_of(render_html(other))
    for value in ("Config change in zeta-service", "zeta-oncall", "Rotate the zeta key"):
        assert value in text
    for mock_word in ("payments", "Release v2.3.1", "Payment speed", "platform-oncall", "Free the deploy lock"):
        assert mock_word not in text
    assert "PEAK VS LIMIT" not in text


def test_clean_run_is_green_and_old_report_has_no_bars():
    """AC-RV1.8: a resolved run has the success badge and green dots; an old report shows next steps only."""
    html = render_html(make("clean")[0])
    assert 'class="hero m-success"' in html
    old = json.loads((ROOT / "docs" / "sample-runs" / "clean.json").read_text())
    old.pop("metrics", None)
    assert "PEAK VS LIMIT" not in render_html(IncidentReport.from_dict(old))
