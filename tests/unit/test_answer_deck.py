"""The answer deck (docs/site/deck.html): numbers come from the committed runs, links are real, budgets hold."""

import colorsys
import json
import re
from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
RUNS = DOCS / "sample-runs"
SCENARIOS = ("clean", "rollback_fails", "injection", "flaky_tools")


def _load(name: str, rel: str):  # noqa: ANN202
    """Import a script from scripts/ by path."""
    spec = util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_log_and_report_agree() -> None:
    """AC-D1.2: each recorded log ends in the same status, steps and tokens as its report JSON."""
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        log = (RUNS / f"{name}.txt").read_text()
        assert f"STATUS: {rep['status']}" in log
        last = max(int(n) for n in re.findall(r"^\[step (\d+)\]", log, re.M))
        assert last == rep["meta"]["steps"]
        assert str(rep["meta"]["tokens"]["prompt"]) in log


def test_sample_reports_hold_no_secrets() -> None:
    """AC-D1.2: the committed reports contain no key-like strings."""
    for name in SCENARIOS:
        text = (RUNS / f"{name}.json").read_text()
        assert not re.search(r"AIza[\w-]{20,}|sk-[A-Za-z0-9]{20,}|api[_-]?key", text, re.I)


def test_architecture_names_entry_point_triggers_and_hosting() -> None:
    """AC-D4.6: the C4 container diagram names the entry point, the triggers and the hosts."""
    svg = (DOCS / "assets" / "diagrams" / "dark" / "c4-containers.svg").read_text()
    for word in ("run.py", "entry point", "GitHub Actions", "CLI", "The Pi", "Nightly schedule", "Gemini API"):
        assert word in svg, word


def test_sample_runs_carry_typed_steps_and_the_new_log_format() -> None:
    """AC-TS5.1: each sample report has steps, each log uses the new line format, and derived ones say so (AC-TS5.2)."""
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        assert rep["steps"] and rep["meta"]["steps_source"] in ("derived", "recorded")
        lines = [x for x in (RUNS / f"{name}.txt").read_text().splitlines() if x.startswith(("[step", "[final"))]
        assert len(lines) == len(rep["steps"])
        assert all(re.match(r"\[(step \d\d|final)\] [a-z ]+, [a-z ]+: ", x) for x in lines)


# ---- deck round 2 (v0.35.0, DR1 to DR7) ----------------------------------------------------------------------------

sys_path_src = str(ROOT / "src")
if sys_path_src not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path_src)
from incident_agent.report import palette  # noqa: E402
from incident_agent.safety.policy import Policy  # noqa: E402

CSS = DOCS / "site" / "deck.css"
JS = DOCS / "site" / "deck.js"


def _svg(name: str) -> str:
    """The dark SVG source of a deck diagram."""
    return (DOCS / "assets" / "diagrams" / "dark" / f"{name}.svg").read_text()


def _text(svg: str) -> str:
    """All text of an SVG joined by spaces."""
    return " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", svg)).replace("&#x27;", "'").replace("&amp;", "&")


def _edges_labelled(svg: str) -> int:
    """Count the arrows of an SVG; fail when one has no label text."""
    groups = re.findall(r'<g class="edge">(.*?)</g>', svg, re.S)
    assert len(groups) == svg.count("marker-end"), "an arrow is drawn outside an edge group"
    assert groups
    for g in groups:
        assert "<text" in g, g[:80]
    return len(groups)


def test_assumptions_name_tools_alerts_and_the_system() -> None:
    """AC-DR2.3: the assumptions on tools, alerts and the system are written in the trade-offs diagram."""
    text = _text(_svg("tradeoffs"))
    for word in ("ASSUMED", "tools:", "alerts:", "system:"):
        assert word in text, word


def test_tools_diagram_shows_read_action_and_sim_with_labelled_arrows() -> None:
    """AC-DR3.1, AC-DR3.2: read tools, action tools, sim endpoints, the guard, each arrow labelled, each."""
    svg = _svg("tools-sim")
    text = _text(svg)
    assert _edges_labelled(svg) >= 5
    reads = (ROOT / "src/incident_agent/tools/read_tools.py").read_text()
    acts = (ROOT / "src/incident_agent/tools/action_tools.py").read_text()
    for name in (
        "get_recent_deployments",
        "get_service_dependencies",
        "get_error_logs",
        "get_metrics_history",
        "get_runbook",
    ):
        assert name in text and f"def {name}" in reads, name
    for name in ("rollback_deployment", "restart_service", "scale_out", "page_oncall"):
        assert name in text and f"def {name}" in acts, name
    for word in ("Sim endpoints", "sim/world.py", "guardrails.py", "read call", "action call"):
        assert word in text, word


def test_c4_has_labelled_arrows_and_names_every_resource() -> None:
    """AC-DR4.1: every arrow of the container diagram has a label and every box names its resource."""
    svg = _svg("c4-containers")
    assert _edges_labelled(svg) >= 10
    text = _text(svg)
    for resource in (
        "run.py",
        "core/agent.py",
        "safety/",
        "guardrails.py",
        "tools/",
        "read_tools",
        "sim/",
        "world.py",
        "report/",
        "schema.py",
    ):
        assert resource in text, resource
    for rel in (
        "run.py",
        "src/incident_agent/safety/guardrails.py",
        "src/incident_agent/sim/world.py",
        "src/incident_agent/report/schema.py",
    ):
        assert (ROOT / rel).exists(), rel


def test_c4_shows_the_page_as_a_sim_record_and_who_triggers_it() -> None:
    """AC-DR4.2, AC-PD1.1: the page is a record in the sim world (no person), the code triggers it."""
    text = _text(_svg("c4-containers"))
    for word in (
        "page records",
        "No one is paged for real",
        "The code decides to page, not the report",
        "healthy",
        "confidence at least 0.7",
        "fix verified",
        "record",
    ):
        assert word in text, word
    assert "Person paged" not in text and "pages with" not in text
    assert Policy().min_confidence == 0.7


def test_deployment_diagram_has_title_nested_nodes_instances_and_legend() -> None:
    """AC-DR4.4: a C4 deployment diagram titled with the environment, nested nodes, instances inside."""
    svg = _svg("c4-deployment")
    text = _text(svg)
    assert "C4 deployment" in text and "nightly" in text
    assert svg.count('class="bx node"') == 3 and svg.count("bx inst") == 5
    nodes = [
        tuple(map(float, m))
        for m in re.findall(
            r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*class="bx node"', svg
        )
    ]
    outer, inner = nodes[0], nodes[1]
    assert outer[0] < inner[0] and outer[1] < inner[1] and outer[0] + outer[2] > inner[0] + inner[2]  # nested
    for word in ("LEGEND", "container instance", "outside system or person", "node: runs what sits inside it"):
        assert word in text, word
    _edges_labelled(svg)


def test_deployment_shows_the_runner_and_the_dev_machine() -> None:
    """AC-DR4.5: nightly is a runner (ubuntu-latest, Python 3.12) with run.py once per scenario; manual is."""
    text = _text(_svg("c4-deployment"))
    for word in (
        "ubuntu-latest",
        "Python 3.12",
        "run.py",
        "clean",
        "rollback_fails",
        "injection",
        "flaky_tools",
        "dev machine",
        ".env",
    ):
        assert word in text, word
    assert text.count("run.py") >= 5


def test_deployment_puts_gemini_and_the_person_outside_and_labels_https() -> None:
    """AC-DR4.6: Gemini API is an outside system, the person is outside the nodes, each arrow says what."""
    svg = _svg("c4-deployment")
    text = _text(svg)
    assert "Gemini API outside system" in text and "outside the nodes" in text
    labels = [
        " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", g))
        for g in re.findall(r'<g class="edge">(.*?)</g>', svg, re.S)
    ]
    assert len(labels) == 3 and sum("HTTPS" in x for x in labels) == 2 and any("incident report" in x for x in labels)


WORKFLOW = ROOT / ".github" / "workflows" / "nightly-run.yml"


def deployment_name_problems(svg_text: str, workflow: str, run_py: str) -> list[str]:
    """Names in the deployment diagram that the workflow or run.py does not hold."""
    problems = [k for k in set(re.findall(r"\b[A-Z][A-Z0-9_]*_KEY\b", svg_text)) if k not in workflow]
    problems += [r for r in ("ubuntu-latest",) if r in svg_text and r not in workflow]
    problems += [
        s for s in ("clean", "rollback_fails", "injection", "flaky_tools") if s in svg_text and s not in workflow
    ]
    problems += [".env"] if ".env" in svg_text and ".env" not in run_py else []
    problems += ["python-version"] if "Python 3.12" in svg_text and '"3.12"' not in workflow else []
    return problems


def test_deployment_names_exist_in_the_workflow_and_a_wrong_name_fails() -> None:
    """AC-DR4.7: every runner, secret and scenario in the deployment diagram exists in nightly-run.yml and run.py."""
    svg_text = _text(_svg("c4-deployment"))
    workflow, run_py = WORKFLOW.read_text(), (ROOT / "run.py").read_text()
    assert deployment_name_problems(svg_text, workflow, run_py) == []
    assert "GEMINI_API_KEY" in svg_text
    assert deployment_name_problems(svg_text + " OPENAI_API_KEY", workflow, run_py) == ["OPENAI_API_KEY"]
    assert deployment_name_problems(svg_text + " ubuntu-latest flaky_tools", "name: x", run_py)


def test_the_person_paged_is_simulated_and_gets_the_report() -> None:
    """AC-DR4.8: the recipient is simulated, page_oncall writes a record to the sim world, the page."""
    text = _text(_svg("c4-containers"))
    for word in ("simulated", "page_oncall writes a record to the sim world", "delivers the incident report"):
        assert word in text, word
    acts = (ROOT / "src/incident_agent/tools/action_tools.py").read_text()
    assert "w.pages.append" in acts and "PD-" in acts


def test_a_paged_run_report_holds_what_the_recipient_needs() -> None:
    """AC-DR4.10: every escalated sample report has summary, status, root cause, evidence, actions, ruled."""
    paged = 0
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        if not rep["escalation"]["paged"]:
            continue
        paged += 1
        for key in ("summary", "status", "evidence", "actions", "ruled_out", "residual_risk", "follow_ups"):
            assert rep[key], (name, key)
        assert rep["root_cause"]["description"] and rep["escalation"]["reason"] and rep["escalation"]["team"]
    assert paged >= 1


def _lum(hex_colour: str) -> float:
    """Relative luminance of a #rrggbb colour."""
    chan = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in chan]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def test_failures_stand_out_against_the_background_and_the_neighbours() -> None:
    """AC-DR5.8: red has a contrast of at least 4.5 on the dark background and is far from the other colours."""
    bg = "#07142a"
    red = palette.COLOURS["failure"]
    assert (_lum(red) + 0.05) / (_lum(bg) + 0.05) >= 4.5
    h_red, s_red, _ = colorsys.rgb_to_hsv(*(int(red[i : i + 2], 16) / 255 for i in (1, 3, 5)))
    for name, other in palette.COLOURS.items():
        if name == "failure":
            continue
        h, sat, _ = colorsys.rgb_to_hsv(*(int(other[i : i + 2], 16) / 255 for i in (1, 3, 5)))
        hue_gap = min(abs(h - h_red), 1 - abs(h - h_red)) * 360
        assert hue_gap >= 30 or abs(sat - s_red) >= 0.3, name
