"""The Evaluation tab of the report page: the run against the golden run of its case, from the compare function."""

from __future__ import annotations

from incident_agent.evaluation.compare import GROUPS, Metric, compare, gate_pass, golden_state
from incident_agent.journey.shared import esc
from incident_agent.report.schema import IncidentReport

CSS = (
    ".tabs{display:flex;gap:6px;margin:0 0 14px}.tabs button{font:inherit;font-weight:700;padding:6px 14px;border-radius:99px;"
    "border:1px solid var(--line);background:#fff;color:var(--mute);cursor:pointer}.tabs button.on{background:var(--ink);"
    "color:#fff;border-color:var(--ink)}.ev-tab table{width:100%;border-collapse:collapse;font-size:13px}.ev-tab td,.ev-tab th"
    "{padding:5px 8px;border-top:1px solid var(--line);text-align:left;vertical-align:top}.ev-tab .grp td{font-weight:800;"
    "color:var(--mute);background:var(--track)}.ev-tab .r-pass{color:#1a7f37;font-weight:800}.ev-tab .r-fail{color:#c0392b;"
    "font-weight:800}.ev-tab .r-n\\/a{color:var(--mute)}.ev-tab code{background:var(--track);padding:2px 6px;border-radius:6px}"
)
JS = (
    "<script>document.querySelectorAll('.tabs button').forEach(function(b){b.onclick=function(){"
    "document.querySelectorAll('.tabs button').forEach(function(x){x.classList.toggle('on',x===b)});"
    "['report','eval'].forEach(function(k){document.getElementById('tab-'+k).hidden=(k!==b.dataset.tab)})}})</script>"
)


def nav() -> str:
    """The two tab buttons, Report first."""
    return (
        '<div class="tabs" role="tablist"><button class="on" data-tab="report" role="tab">Report</button>'
        '<button data-tab="eval" role="tab">Evaluation</button></div>'
    )


def _model_line(r: IncidentReport) -> str:
    """The model of the run, live or scripted."""
    m = str(r.meta.get("model") or "unknown")
    return f"{m} ({'scripted' if m == 'offline-script' else 'live'})"


def _table(metrics: list[Metric]) -> str:
    """The metrics by group: result, run value, golden value."""
    by = {m.name: m for m in metrics}
    rows = ""
    for group, names in GROUPS:
        rows += f'<tr class="grp"><td colspan="4">{group}</td></tr>'
        for n in names:
            m = by[n]
            rows += (
                f'<tr><td>{n}</td><td class="r-{m.result}">{m.result.upper() if m.result == "fail" else m.result}</td>'
                f"<td>{esc(m.run)}</td><td>{esc(m.golden)}</td></tr>"
            )
    return f"<table><tr><th>Metric</th><th>Result</th><th>Run</th><th>Golden</th></tr>{rows}</table>"


def _facts(r: IncidentReport) -> str:
    """The values of the run, with no result, when there is nothing to compare with."""
    rc = r.root_cause
    return (
        f"{esc(r.status)}, cause {esc(rc.get('culprit_service'))} / {esc(rc.get('category'))}, "
        f"{esc(r.meta.get('steps'))} steps, {sum((r.meta.get('tokens') or {}).values()):,} tokens"
    )


def panel(r: IncidentReport, case: str | None) -> str:
    """The Evaluation tab content (hidden until its button is pressed)."""
    name = case or "<case>"
    state, golden = golden_state(case, None) if case else ("none", None)
    head = f"<p><b>Run:</b> {esc(_model_line(r))}"
    if golden is None or state == "unapproved":
        why = "No approved golden" if state != "unapproved" else "The golden is not approved yet"
        return (
            f'<div id="tab-eval" class="ev-tab sec2" hidden>{head}</p><div class="card2 txt"><p>{why} for {esc(name)} yet, '
            f"so nothing to compare.</p><p>Run values: {_facts(r)}</p><p>Create one from a run you checked:</p>"
            f"<p><code>scripts/dev.sh golden {esc(name)} --from build/journey/{esc(name)}/report.json</code></p>"
            "<p>It counts once the owner sets meta.golden.approved to true.</p></div></div>"
        )
    metrics = compare(golden, r.to_dict())
    gate = [m for m in metrics if m.gate]
    bad = [m for m in gate if m.result != "pass"]
    verdict = (
        "PASS" if gate_pass(metrics) else f"FAIL, {len(gate) - len(bad)} of {len(gate)} ({bad[0].name}: {bad[0].run})"
    )
    src = f"docs/golden/{name}.json ({state})"
    return (
        f'<div id="tab-eval" class="ev-tab sec2" hidden>{head} &nbsp; <b>Golden:</b> {esc(src)}</p>'
        f'<p><b>Gate:</b> {esc(verdict)}</p><div class="card2">{_table(metrics)}</div>'
        f'<p class="sm2">Reliability needs N runs: <code>scripts/dev.sh benchmark --model {esc(r.meta.get("model"))} --case {esc(name)}</code></p></div>'
    )
