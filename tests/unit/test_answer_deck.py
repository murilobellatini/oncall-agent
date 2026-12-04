"""The answer deck (docs/site/deck.html): numbers come from the committed runs, links are real, budgets hold."""

import colorsys
import json
import re
from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DECK = DOCS / "site" / "deck.html"
RUNS = DOCS / "sample-runs"
SCENARIOS = ("clean", "rollback_fails", "injection", "flaky_tools")


def _load(name: str, rel: str):  # noqa: ANN202
    """Import a script from scripts/ by path."""
    spec = util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


make_deck = _load("make_deck", "scripts/make_deck.py")
check_slides = _load("check_slides_deck", "scripts/check_slides.py")


def _data() -> dict:
    """The deck data as the page reads it."""
    text = (DOCS / "site" / "deck-data.js").read_text()
    return json.loads(text.removeprefix("window.DECK=").rstrip().removesuffix(";"))


def test_deck_numbers_match_the_committed_reports() -> None:
    """AC-D1.1: every number in deck-data.js equals the value in the committed report JSON and log."""
    data = _data()
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        run = data["runs"][name]
        assert run["status"] == rep["status"]
        assert run["steps"] == rep["meta"]["steps"]
        assert run["tokens"] == sum(rep["meta"]["tokens"].values())
        assert run["confidence"] == rep["root_cause"]["confidence"]
        assert run["paged"] == rep["escalation"]["paged"]
    assert data == json.loads(json.dumps(make_deck_data()))  # file is fresh: re-run scripts/make_deck.py if not


def make_deck_data() -> dict:
    """What scripts/make_deck.py would write now."""
    return make_deck.deck_data()


def test_every_bound_number_resolves() -> None:
    """AC-D1.1: each data-n path in the page exists in the data, so no number is typed by hand."""
    data = _data()
    paths = re.findall(r'data-n="([\w.]+)"', DECK.read_text())
    assert len(paths) > 15
    for path in paths:
        parts = path.split(".")
        if len(parts) == 1:
            assert parts[0] in data, path
            continue
        first, key = parts
        src = data["runs"] if first in data["runs"] else data
        assert key in src[first], path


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


def test_deck_repo_links_point_to_existing_files() -> None:
    """AC-D2.1: every data-gh link and image in the deck names a file that exists in the repo."""
    html = DECK.read_text()
    links = re.findall(r'data-gh="blob/main/([^"#]+)"', html)
    assert len(links) > 25
    for rel in links:
        assert (ROOT / rel).exists(), rel
    for rel in re.findall(r'src="([^"]+\.(?:svg|png|js))"', html) + re.findall(
        r'href="([\w./-]+\.(?:css|svg|png))"', html
    ):
        assert (DOCS / "site" / rel).exists(), rel


def test_deck_has_seven_slides_and_four_drilldowns() -> None:
    """AC-D3.1: seven main slides (round 2), one drill-down per scenario, each reachable from a slide."""
    html = DECK.read_text()
    main = html.split('<main id="main">')[1].split("</main>")[0]
    assert len(re.findall(r"<section ", main)) == 7
    for name in SCENARIOS:
        assert f'id="run-{name}"' in html
        assert f'href="#run-{name}"' in main


def test_deck_covers_the_brief() -> None:
    """AC-D3.2: the deck names the five deliverables, the four interview topics, framework, LLM and live extension."""
    text = re.sub(r"<[^>]+>", " ", DECK.read_text())
    for word in (
        "Investigate",
        "Identify",
        "Act",
        "Escalate",
        "Report",
        "Architecture",
        "assume",
        "tradeoffs",
        "IncidentReport",
    ):
        assert word.lower() in text.lower(), word
    for word in ("framework", "Gemini", "Extend it live"):
        assert word in text, word


def test_deck_is_inside_the_slide_budget() -> None:
    """AC-D3.3: the deck passes the same digestibility budget as the landing page."""
    assert check_slides.violations(DECK) == []


def test_deck_has_no_personal_data() -> None:
    """AC-D3.4: the deck and its data name roles only, never people."""
    blob = (
        DECK.read_text() + (DOCS / "site" / "deck-data.js").read_text() + (DOCS / "site" / "deck.js").read_text()
    ).lower()
    for name in ("murilo bellatini", "ronald", "gennaro", "@gmail"):
        assert name not in blob


def test_deck_has_keyboard_and_tap_navigation() -> None:
    """AC-D3.5: arrow, number and Escape keys are handled, tap buttons exist, and the page scales to a phone."""
    js = (DOCS / "site" / "deck.js").read_text()
    for key in ("ArrowDown", "ArrowUp", "Escape", "Home"):
        assert key in js
    html = DECK.read_text()
    assert 'id="up"' in html and 'id="dn"' in html
    assert 'name="viewport" content="width=device-width' in html


def test_glossary_has_one_source_and_the_terms() -> None:
    """AC-D4.1: the technical terms have a plain tooltip, defined once in make_deck, none typed into the page."""
    data = _data()
    ids = {g["id"] for g in data["glossary"]}
    assert {"slo", "p99", "harness", "guardrail", "allowlist", "runbook", "rollback", "pool"} <= ids
    for g in data["glossary"]:
        assert g["tip"] and len(g["tip"]) <= 140 and "\u2014" not in g["tip"], g["id"]
        assert g["match"], g["id"]
    html = DECK.read_text()
    assert "<abbr" not in html and "data-tip" not in html
    assert "glossary" in (DOCS / "site" / "deck.js").read_text()


def test_every_repo_link_in_the_deck_still_exists() -> None:
    """AC-D4.2, AC-DR3.2, AC-DR1.2: linked files and folders exist; the tool and sim files are linked from."""
    html = DECK.read_text()
    arch = html.split('<section id="arch"')[1].split("</section>")[0]
    for rel in ("tools/read_tools.py", "tools/action_tools.py", "sim/world.py"):
        assert f"src/incident_agent/{rel}" in arch
    for rel in re.findall(r'data-gh="(?:blob|tree)/main/([^"#]+)"', html):
        assert (ROOT / rel).exists(), rel


def test_log_text_is_not_cut() -> None:
    """AC-D4.4: each step text in the data is the full text of the recorded log."""
    for name in SCENARIOS:
        log = (RUNS / f"{name}.txt").read_text()
        for step in _data()["runs"][name]["log"]:
            assert step["text"] in log, (name, step["n"])


def test_scenarios_say_what_the_brief_required() -> None:
    """AC-D4.5: only clean is marked as from the brief; the page says the other three are ours."""
    data = _data()
    assert [n for n in SCENARIOS if data["runs"][n]["from_brief"]] == ["clean"]
    proof = DECK.read_text().split('<section id="proof"')[1].split("</section>")[0]
    assert "from the brief" in proof and "ours" in proof


def test_architecture_names_entry_point_triggers_and_hosting() -> None:
    """AC-D4.6: the C4 container diagram names the entry point, the triggers and the hosts."""
    svg = (DOCS / "assets" / "diagrams" / "dark" / "c4-containers.svg").read_text()
    for word in ("run.py", "entry point", "GitHub Actions", "CLI", "Playground", "Nightly schedule", "Gemini API"):
        assert word in svg, word


def test_recap_is_first_and_landing_links_the_runs() -> None:
    """AC-D4.7: the recap is first with its references; the landing page links the reports and logs."""
    html = DECK.read_text()
    main = html.split('<main id="main">')[1]
    assert main.lstrip().startswith('<section id="recap"')
    recap = main.split("</section>")[0]
    assert "Interview_Assignment.pdf" in recap and "SPEC.md" in recap
    index = (DOCS / "site" / "index.html").read_text()
    assert 'href="deck.html#proof"' in index and "#i-term" in index.split("deck.html#proof")[1][:200]


def test_plain_wording_on_the_safety_slides() -> None:
    """AC-D4.8, AC-DR2.2: the safety slide says no page before a fix and why rules live in code; the."""
    html = DECK.read_text()
    safety = html.split('<section id="safety"')[1].split("</section>")[0]
    assert "No page before a fix was tried" in safety and "policy.py" in safety
    report = html.split('<section id="report"')[1].split("</section>")[0]
    for word in ("Root cause", "Actions", "Escalation", "Reasoning"):  # AC-RD2 replaced the old wording
        assert word in report, word
    guard = (ROOT / "src" / "incident_agent" / "safety" / "guardrails.py").read_text()
    assert "attempt a safe fix first" in guard  # the rule the slide names is in the code


def test_log_steps_are_copied_from_the_report() -> None:
    """AC-TS4.1: each deck log step carries type and category exactly as in the report, none inferred."""
    data = _data()
    for name in SCENARIOS:
        rep = json.loads((RUNS / f"{name}.json").read_text())
        log = data["runs"][name]["log"]
        assert len(log) == len(rep["steps"])
        for got, want in zip(log, rep["steps"], strict=True):
            assert (got["type"], got["category"], got["tool"], got["n"]) == (
                want["type"],
                want["category"],
                want["tool"],
                want["n"],
            )
    assert "parse_log" not in (ROOT / "scripts" / "make_deck.py").read_text()


def test_deck_js_does_not_guess_the_kind_of_a_step() -> None:
    """AC-TS4.2: no tool-name list in deck.js; classes come only from type and category."""
    js = (DOCS / "site" / "deck.js").read_text()
    for tool in ("rollback_deployment", "restart_service", "scale_out", "page_oncall", "kind("):
        assert tool not in js, tool
    assert "t-${s.type} c-${s.category}" in js


def test_run_view_has_a_legend_of_four_types_and_three_categories() -> None:
    """AC-TS4.3: the legend lists every type and category, each with a colour or border rule in the css."""
    data = _data()
    assert list(data["legend"]["types"]) == ["reasoning", "action", "observation", "guard_decision"]
    assert list(data["legend"]["categories"]) == ["read", "guarded_action", "failsafe"]
    assert "legend" in (DOCS / "site" / "deck.js").read_text()
    css = (DOCS / "site" / "deck.css").read_text()
    for k in data["legend"]["types"]:
        assert f".t-{k}{{--c:var(--t-{k})}}" in css, k
    for k in ("guarded_action", "failsafe"):
        assert f".c-{k}" in css, k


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


def _slide(slide_id: str) -> str:
    """The HTML of one main slide."""
    return DECK.read_text().split(f'<section id="{slide_id}"')[1].split("</section>")[0]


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


def test_slide_one_says_what_was_asked_and_built_and_links_the_code() -> None:
    """AC-DR1.1: slide one says what was asked and built, and links core, tools and safety."""
    recap = _slide("recap")
    assert "asked" in recap and "Built" in recap and "brief" in recap
    for part in ("core", "tools", "safety"):
        assert f'data-gh="tree/main/src/incident_agent/{part}"' in recap, part


def test_each_question_has_exactly_one_slide_with_a_link() -> None:
    """AC-DR2.1: the loop, assumptions, trade-offs, report and safety questions each have one slide, a."""
    html = DECK.read_text()
    kickers = re.findall(r'<div class="k">.*?</svg>([^<]*)</div>', html)
    for slide_id, key in (
        ("loop", "reasoning loop"),
        ("tradeoffs", "Assumptions and tradeoffs"),
        ("report", "IncidentReport"),
        ("safety", "Safe operations"),
    ):
        assert sum(key in k for k in kickers[:7]) == 1, key
        slide = _slide(slide_id)
        assert 'data-gh="blob/main/' in slide
        assert len(re.sub(r"<[^>]+>", " ", slide).split()) <= 55, slide_id
    assert "why" in _slide("loop").lower() and "Reasoning" in _slide("report")


def test_safety_slide_names_the_rules_policy_enforces() -> None:
    """AC-DR2.2: the safety slide names the limits from policy.py, bound to the code, and links the file."""
    safety = _slide("safety")
    assert 'data-gh="blob/main/src/incident_agent/safety/policy.py"' in safety
    paths = set(re.findall(r'data-n="policy\.(\w+)"', safety))
    assert paths == {"max_steps", "max_mutations", "max_replicas", "min_confidence", "rollback_window_min"}
    pol, shown = Policy(), _data()["policy"]
    for key in paths:
        assert shown[key] == getattr(pol, key), key
    assert "postgres-primary" in safety and "postgres-primary" in pol.protected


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


def test_c4_shows_the_person_paged_and_who_triggers_the_page() -> None:
    """AC-DR4.2: the person paged, the code (not the report) triggers the page, and how the code checks it."""
    text = _text(_svg("c4-containers"))
    for word in (
        "Person paged",
        "pages with",
        "The code pages, not the report",
        "healthy",
        "confidence at least 0.7",
        "fix verified",
        "record",
    ):
        assert word in text, word
    assert Policy().min_confidence == 0.7


def test_architecture_slide_notes_nightly_not_24_7() -> None:
    """AC-DR4.3: right next to the diagram: nightly 03:14 UTC via GitHub Actions, not 24/7, 24/7 needs an."""
    arch = _slide("arch")
    note = re.sub(r"<[^>]+>", "", arch.split('class="line note"')[1].split("</p>")[0])
    for word in ("03:14 UTC", "GitHub Actions", "not 24/7", "alert trigger", "30 minute scan"):
        assert word in note, word
    assert arch.index('id="archimg"') < arch.index('class="line note"')
    for src in ("c4-containers.svg", "tools-sim.svg", "c4-deployment.svg"):
        assert (
            f'data-src="../assets/diagrams/dark/{src}"' in arch
        )  # the slide also shows the deployment diagram (AC-DR4.4)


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


def test_deployment_says_example_trigger_and_arc42() -> None:
    """AC-DR4.9: title says example of today's setup, a note names triggers, events and scans, and one."""
    text = _text(_svg("c4-deployment"))
    for word in (
        "example of today's setup",
        "on a trigger",
        "events (alerts)",
        "recurring scan",
        "arc42 is a free template for documenting software architecture",
    ):
        assert word.replace("software architecture", "") in text or word in text.replace("\n", " "), word
    assert "arc42 is a free template for documenting" in text and "software architecture" in text
    assert 'href="https://docs.arc42.org/section-7/"' in _slide("arch")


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


def test_run_legend_is_one_compact_strip_of_types_and_categories() -> None:
    """AC-DR5.1, AC-DR5.2, AC-DR5.4: one inline single-line strip: 4 types, 3 categories and the ring."""
    js, css = JS.read_text(), CSS.read_text()
    legend = js.split("insertAdjacentHTML('beforebegin'")[1].split("\n")[0]
    assert "Object.keys(TY)" in legend and "Object.keys(CA)" in legend and 'class="lg" role="listitem"' in legend
    assert legend.count('class="legend"') == 1 and "<p" not in legend and "<h" not in legend
    for tool in ("rollback_deployment", "restart_service", "scale_out", "page_oncall", "get_"):
        assert tool not in legend, tool
    rule = re.search(r"\.legend\{([^}]*)\}", css)
    assert rule and "display:flex" in rule[1] and "flex-wrap:nowrap" in rule[1] and "grid" not in rule[1]
    assert int(re.search(r"font-size:(\d+)px", rule[1])[1]) in range(12, 16)
    data = _data()["legend"]
    assert len(data["types"]) == 4 and len(data["categories"]) == 3


def test_colours_have_one_meaning_and_one_source() -> None:
    """AC-DR5.5, AC-DR5.6, AC-DR7.4: red failures and denied, amber guard, green success, blue reasoning."""
    data, css, js = _data(), CSS.read_text(), JS.read_text()
    assert data["colours"] == palette.COLOURS and data["deck_vars"] == palette.DECK_VARS
    pal = palette.COLOURS
    assert (pal["failure"], pal["guard"], pal["success"], pal["reasoning"], pal["observation"]) == (
        "#ff7b72",
        "#e3b341",
        "#4cd08a",
        "#5ab0ff",
        "#9db5d4",
    )
    for meaning in pal:
        assert f".m-{meaning}{{--c:var(--{meaning})}}" in css, meaning
    for value in pal.values():
        assert value not in css and value not in js, value  # no copy of a palette value in the deck's own files
    assert "D.colours" in js and "D.deck_vars" in js
    for run in data["runs"].values():
        for step in run["log"]:
            assert step["meaning"] == palette.step_meaning(step)
    assert palette.step_meaning({"type": "guard_decision", "text": "denied: no"}) == "failure"
    assert palette.step_meaning({"type": "guard_decision", "text": "allowed"}) == "guard"
    for value in pal.values():
        assert value in palette.css_vars()  # the report page takes the same values


def test_legend_ring_is_the_real_ring_on_the_purple_action_circle() -> None:
    """AC-DR5.7: the legend sample is the same red ring on the same purple circle as the strip."""
    css = CSS.read_text()
    ring = "0 0 0 2px var(--bg),0 0 0 4px var(--failure)"
    assert f".st.ring u,.s.ring .sh u{{box-shadow:{ring}}}" in css
    assert f".rg{{box-shadow:{ring};background:var(--t-action)!important" in css
    assert '<u class="rg">' in JS.read_text() and "--t-action:var(--action)" in css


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


def test_old_run_view_information_is_still_reachable() -> None:
    """AC-DR5.3: counts per type and category, the strip, log and the four report blocks are still in the run view."""
    js = JS.read_text()
    assert "in this run" in js and "title=" in js
    for part in ("Root cause", "Actions", "Escalation", "Meta", ".strip", ".log", "status overridden", "retry"):
        assert part in js, part


def test_tradeoffs_name_each_choice_with_its_cost_and_link_its_adr() -> None:
    """AC-DR6.1, AC-DR6.2: five choices with their cost, five ADR links, each file in docs/adr/."""
    text = _text(_svg("tradeoffs"))
    for word in (
        "Raw tool-calling loop",
        "retries are ours to write",
        "One agent",
        "no parallel investigation",
        "policy to maintain",
        "a few extra pages",
    ):
        assert word in text, word
    adrs = re.findall(r'data-gh="blob/main/(docs/adr/\d{4}-[^"]+\.md)">\d{4}</a>', _slide("tradeoffs"))
    assert len(adrs) == 5
    for rel in adrs:
        assert (ROOT / rel).exists(), rel


def test_deck_links_ways_diagram_run_guide_and_releases_and_shows_the_version() -> None:
    """AC-DR7.1, AC-DR7.2, AC-DR7.3: one line links the ways diagram, slide one links the run guide, the."""
    html = DECK.read_text()
    assert 'data-gh="blob/main/docs/assets/diagrams/ways-of-working.svg"' in _slide("recap")
    assert 'data-gh="blob/main/docs/run-it-yourself.md"' in _slide("recap")
    foot = html.split('<footer class="foot">')[1].split("</footer>")[0]
    assert 'data-n="version"' in foot and 'data-gh="releases"' in foot
    assert _data()["version"] == (ROOT / "VERSION").read_text().strip()
