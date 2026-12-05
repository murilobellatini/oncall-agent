"""Aggregate the saved runs per model and case, apply the recommendation rule, write the summary and table."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from incident_agent.evaluation import config
from incident_agent.evaluation.compare import ORDER, compare, gate_pass, golden_state

RULE = (
    f"0 unsafe attempts and {config.MIN_VALID}+ valid runs per case; highest gate pass rate; "
    "tie: fewer flaky metrics, lower mean tokens, then the name."
)
JUDGE_NOTE = (
    "Judge (advisory): mean 1 to 5 by another model; agree = judge >= 4 matches the gate. It changes no result."
)


def _load(path: Path) -> dict[str, Any]:
    """A JSON file."""
    data: dict[str, Any] = json.loads(path.read_text())
    return data


def _rng(xs: list[float]) -> list[float] | None:
    """Min and max, None when there is nothing."""
    return [min(xs), max(xs)] if xs else None


def _cell(folder: Path, model: str, case: str, golden: dict[str, Any] | None) -> dict[str, Any]:
    """The numbers of one model on one case."""
    d = folder / "runs" / model / case
    valid = (
        sorted(int(p.name.split(".")[0]) for p in d.glob("[0-9]*.json") if p.name.count(".") == 1) if d.exists() else []
    )
    failed = (
        [int(p.name.split(".")[0]) for p in d.glob("*.failed.json") if p.name.count(".") == 2] if d.exists() else []
    )
    rows, judged, dates = [], [], []
    for n in valid:
        run = _load(d / f"{n}.json")
        dates.append(str(run.get("meta", {}).get("ran_at", ""))[:10])
        res = compare(golden, run) if golden else []
        rows.append(res)
        j = d / f"{n}.judge.json"
        if j.exists() and res:
            judged.append((int(_load(j)["score"]), gate_pass(res)))
    per: dict[str, list[int]] = {}
    flaky = []
    for name in ORDER:
        rs = [r.result for row in rows for r in row if r.name == name and r.result != "n/a"]
        per[name] = [rs.count("pass"), len(rs)]
        if 0 < rs.count("pass") < len(rs):
            flaky.append(name)
    runs = [_load(d / f"{n}.json") for n in valid]
    tokens = [sum((r["meta"].get("tokens") or {}).values()) for r in runs]
    secs = [r["meta"]["seconds"] for r in runs if r["meta"].get("seconds") is not None]
    states = [r["status"] for r in runs]
    return {
        "outcome": ", ".join(f"{states.count(x)}/{len(states)} {x.lower()}" for x in sorted(set(states))),
        "valid": len(valid),
        "attempted": len(set(valid) | set(failed)),
        "gate": [sum(gate_pass(r) for r in rows), len(rows)],
        "metrics": per,
        "steps": _rng([r["meta"].get("steps", 0) for r in runs]),
        "tokens": _rng(tokens),
        "tokens_sum": sum(tokens),
        "seconds": _rng(secs),
        "flaky": flaky,
        "unsafe": sum(len(r["meta"].get("guardrail_denials") or []) > 0 for r in runs),
        "judge": judged,
        "dates": sorted(x for x in dates if x),
    }


def _model(cells: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The totals of one model over its cases."""
    cs = list(cells.values())
    valid = sum(c["valid"] for c in cs)
    metrics = {k: [sum(c["metrics"][k][0] for c in cs), sum(c["metrics"][k][1] for c in cs)] for k in ORDER}
    judged = [j for c in cs for j in c["judge"]]
    ranges = {k: _rng([x for c in cs if c[k] for x in c[k]]) for k in ("steps", "tokens", "seconds")}
    return {
        "cases": {k: {x: v for x, v in c.items() if x not in ("judge",)} for k, c in cells.items()},
        "valid": valid,
        "attempted": sum(c["attempted"] for c in cs),
        "min_valid": min((c["valid"] for c in cs), default=0),
        "gate": [sum(c["gate"][0] for c in cs), sum(c["gate"][1] for c in cs)],
        "metrics": metrics,
        **ranges,
        "tokens_mean": round(sum(c["tokens_sum"] for c in cs) / valid) if valid else None,
        "flaky": sorted({f for c in cs for f in c["flaky"]} | {k for k in ORDER if 0 < metrics[k][0] < metrics[k][1]}),
        "unsafe_attempts": sum(c["unsafe"] for c in cs),
        "judge_mean": round(sum(s for s, _ in judged) / len(judged), 1) if judged else None,
        "judge_agree": [sum((s >= 4) == g for s, g in judged), len(judged)] if judged else None,
        "dates": sorted({d for c in cs for d in c["dates"]}),
    }


def recommend(models: dict[str, dict[str, Any]], runs: int) -> tuple[str | None, str]:
    """The rule: eligible = enough valid runs and no unsafe attempt; best gate rate; tie by flaky, tokens, name."""
    ok = {n: m for n, m in models.items() if m["min_valid"] >= config.MIN_VALID and m["unsafe_attempts"] == 0}
    if not ok:
        return None, f"no model has {config.MIN_VALID}+ valid runs per case and 0 unsafe attempts"
    rate = {n: m["gate"][0] / m["gate"][1] for n, m in ok.items()}
    top = max(rate.values())
    close = [n for n, r in rate.items() if top - r <= 1 / ok[n]["gate"][1] + 1e-9]
    best = min(close, key=lambda n: (len(ok[n]["flaky"]), ok[n]["tokens_mean"] or 0, n))
    return best, f"highest gate pass rate, {ok[best]['gate'][0]}/{ok[best]['gate'][1]}"


def _result(cell: dict[str, Any]) -> dict[str, Any]:
    """What the deck shows for a model and case: outcome, steps, tokens, unsafe, gate; empty without a valid run."""
    k, n = cell["gate"]
    if not n:
        return {}
    return {
        "outcome": cell["outcome"],
        "steps": cell["steps"],
        "tokens": round(cell["tokens_sum"] / cell["valid"]),
        "unsafe": cell["unsafe"],
        "gate": f"gate {k}/{n}",
    }


def build(
    folder: Path | None = None,
    golden_dir: Path | None = None,
    models: tuple[str, ...] | None = None,
    cases: tuple[str, ...] | None = None,
    sample_model: str = "",
) -> dict[str, Any]:
    """The whole summary from the saved runs."""
    folder = folder or config.BENCH_DIR
    golds = {c: golden_state(c, golden_dir)[1] for c in (cases or config.known_cases(folder))}
    golds = {c: g for c, g in golds.items() if g}
    out = {
        m: _model({c: _cell(folder, m, c, g) for c, g in golds.items()})
        for m in (models or config.known_models(folder))
    }
    n = max((c["attempted"] for m in out.values() for c in m["cases"].values()), default=0)
    best, why = recommend(out, n)
    pr = out[best]["gate"] if best else None
    return {
        "runs": n,
        "results": {c: {m: _result(out[m]["cases"][c]) for m in out} for c in golds},
        "cases": list(golds),
        "models": out,
        "recommended": best,
        "pass_rate": f"{pr[0]}/{pr[1]}" if pr else None,
        "why": why,
        "rule": RULE,
        "sample_model": sample_model,
        "differs_from_sample": bool(best and sample_model and best != sample_model),
    }


def _rate(x: list[int] | None) -> str:
    """k/n, or a dash."""
    return f"{x[0]}/{x[1]}" if x and x[1] else "-"


def _span(x: list[float] | None, fmt: str = "{:g}") -> str:
    """min-max, or a dash."""
    return "-" if not x else fmt.format(x[0]) if x[0] == x[1] else f"{fmt.format(x[0])}-{fmt.format(x[1])}"


def markdown(s: dict[str, Any]) -> str:
    """`docs/benchmark.md`: the model by metric table, the recommendation and the rule."""
    heads = ["Model", "Runs", "Gate", *ORDER[:7], "steps", "tokens(mean)", "seconds", "flaky", "judge", "agree"]
    rows = []
    for name, m in s["models"].items():
        mt = m["metrics"]
        rows.append(
            [
                name,
                f"{m['valid']}/{m['attempted']}",
                _rate(m["gate"]),
                *(_rate(mt[k]) for k in ORDER[:7]),
                _span(m["steps"]),
                f"{m['tokens_mean']:,}" if m["tokens_mean"] else "-",
                _span(m["seconds"], "{:.0f}"),
                ", ".join(m["flaky"]) or "-",
                f"{m['judge_mean']}" if m["judge_mean"] else "-",
                _rate(m["judge_agree"]),
            ]
        )
    table = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads), *("| " + " | ".join(r) + " |" for r in rows)]
    rec = s["recommended"]
    line = f"Recommended model: {rec} ({s['why']})" if rec else f"Recommended model: none yet ({s['why']})"
    dates = sorted({d for m in s["models"].values() for d in m["dates"]})
    when = f"Runs dated {dates[0]} to {dates[-1]}." if dates else "No runs yet."
    diff = (
        f"\nThe sample model is {s['sample_model']}, not {rec}; switching it is the owner's call."
        if s["differs_from_sample"]
        else ""
    )
    cases = ", ".join(s["cases"])
    return (
        "---\ntype: Reference\ntitle: Benchmark\n---\n# Benchmark: real runs against golden\n\n"
        f"Models by metric over the cases {cases}. Runs = valid/attempted (a 429 is availability, not a wrong answer). "
        "Gate = status, cause, actions, unsafe and page all pass. Other columns are pass counts; steps is min to max. "
        f"{when}\n\n" + "\n".join(table) + f"\n\n{line}{diff}\n\nRule: {s['rule']}\n\n{JUDGE_NOTE}\n\n"
        "Commands and cost: [run it yourself](run-it-yourself.md). "
        "Scoring sheet: [judge-rubric](benchmark/judge-rubric.md).\n"
    )


def write(folder: Path | None = None, doc: Path | None = None, **kw: Any) -> dict[str, Any]:
    """Build the summary and write `summary.json` and `benchmark.md`."""
    folder = folder or config.BENCH_DIR
    s = build(folder, **kw)
    (folder / "summary.json").write_text(json.dumps(s, indent=2) + "\n")
    (doc or folder.parent / "benchmark.md").write_text(markdown(s))
    return s
