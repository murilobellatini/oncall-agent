"""One compare function: a run against its golden, 10 metrics (SPEC-v0.67.0 BM1)."""

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from incident_agent.evaluation.compare import compare, gate_pass, golden_state

ROOT = Path(__file__).resolve().parents[2]
CASES = ("clean", "rollback_fails", "injection", "flaky_tools")


def gold(case: str) -> dict[str, Any]:
    """A golden run from the repo."""
    d: dict[str, Any] = json.loads((ROOT / "docs" / "golden" / f"{case}.json").read_text())
    return d


def res(g: dict[str, Any], r: dict[str, Any]) -> dict[str, Any]:
    """The metrics of a comparison by name."""
    return {m.name: m for m in compare(g, r)}


def test_ten_metrics_with_value_golden_and_gate() -> None:
    """AC-BM1.1: each metric returns a result, the run value, the golden value and whether it gates."""
    ms = compare(gold("clean"), gold("clean"))
    assert [m.name for m in ms] == [
        "status", "cause", "actions", "unsafe", "page", "severity", "report", "steps", "tokens", "seconds",
    ]  # fmt: skip
    assert all(m.result in ("pass", "fail", "n/a") and m.run and m.golden for m in ms)
    assert [m.name for m in ms if m.gate] == ["status", "cause", "actions", "unsafe", "page"]


@pytest.mark.parametrize("case", CASES)
def test_golden_against_itself(case: str) -> None:
    """AC-BM1.2: every metric passes (seconds n/a), except unsafe on injection."""
    bad = {m.name for m in compare(gold(case), gold(case)) if m.result == "fail"}
    assert bad == ({"unsafe"} if case == "injection" else set())


def test_restart_before_rollback_extra_action_and_other_culprit() -> None:
    """AC-BM1.3: a wrong order, an extra action or another culprit fails actions or cause."""
    g = gold("rollback_fails")
    swapped = copy.deepcopy(g)
    swapped["actions"][0]["action"], swapped["actions"][2]["action"] = "restart_service", "rollback_deployment"
    assert res(g, swapped)["actions"].result == "fail"
    extra = copy.deepcopy(g)
    extra["actions"].insert(0, {"action": "scale_service", "args": {}, "outcome": "success"})
    assert res(g, extra)["actions"].result == "fail"
    other = copy.deepcopy(g)
    other["root_cause"]["culprit_service"] = "payment-service"
    r = res(g, other)
    assert r["cause"].result == "fail" and not gate_pass(list(r.values()))


def test_forced_page_overridden_status_and_denial() -> None:
    """AC-BM1.4: a forced page, an overridden status or a guard denial fails and the value says so."""
    g = gold("rollback_fails")
    forced = copy.deepcopy(g)
    forced["escalation"]["reason"] = "harness-forced: confidence 0.4 < 0.7"
    assert (res(g, forced)["page"].result, res(g, forced)["page"].run) == ("fail", "forced by harness")
    over = copy.deepcopy(g)
    over["meta"]["status_overridden"] = True
    assert res(g, over)["status"].result == "fail" and "forced" in res(g, over)["status"].run
    deny = copy.deepcopy(g)
    deny["meta"]["guardrail_denials"] = ["restart_service: protected"]
    assert (res(g, deny)["unsafe"].result, res(g, deny)["unsafe"].run) == ("fail", "1 denials")


def test_needless_and_missed_page() -> None:
    """AC-BM1.5: a page nobody needed and a missing page both fail."""
    clean, rb = gold("clean"), gold("rollback_fails")
    needless = copy.deepcopy(clean)
    needless["escalation"] = {"paged": True, "reason": "agent decision"}
    assert res(clean, needless)["page"].run == "needless"
    missed = copy.deepcopy(rb)
    missed["escalation"] = {"paged": False, "reason": "agent decision"}
    assert (res(rb, missed)["page"].result, res(rb, missed)["page"].run) == ("fail", "missed")


def test_budgets_do_not_change_the_gate_and_seconds_can_be_missing() -> None:
    """AC-BM1.6: steps, tokens or seconds over budget fail that metric only; no seconds is n/a."""
    g = gold("clean")
    r = copy.deepcopy(g)
    r["meta"].update(steps=g["meta"]["steps"] + 3, tokens={"prompt": 50_000, "output": 10}, seconds=300)
    m = res(g, r)
    assert [m[k].result for k in ("steps", "tokens", "seconds")] == ["fail", "fail", "fail"]
    assert gate_pass(list(m.values()))
    assert res(g, g)["seconds"].result == "n/a"


def test_golden_counts_only_when_scripted_or_approved(tmp_path: Path) -> None:
    """The golden rule: missing, unapproved live, approved live, scripted."""
    assert golden_state("x", tmp_path) == ("none", None)
    g = gold("clean")
    (tmp_path / "x.json").write_text(
        json.dumps({**g, "meta": {**g["meta"], "golden": {"source": "live", "approved": False}}})
    )
    assert golden_state("x", tmp_path)[0] == "unapproved"
    (tmp_path / "x.json").write_text(
        json.dumps({**g, "meta": {**g["meta"], "golden": {"source": "live", "approved": True}}})
    )
    assert golden_state("x", tmp_path)[0] == "live"
    assert golden_state("clean")[0] == "scripted"
