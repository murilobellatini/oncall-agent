"""v0.75.0 (#106): the saved report keeps its JSON form, byte for byte."""

import json
from pathlib import Path

import pytest

from incident_agent.report.schema import IncidentReport

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = sorted((ROOT / "docs" / "sample-runs").glob("*.json"))


def test_ac_dl2_there_are_four_samples() -> None:
    """AC-DL2: the four committed samples exist, so the round trip below is not empty."""
    assert [p.stem for p in SAMPLES] == ["clean", "flaky_tools", "injection", "rollback_fails"]


@pytest.mark.parametrize("path", SAMPLES, ids=lambda p: p.stem)
def test_ac_dl2_a_sample_loads_and_saves_unchanged(path: Path) -> None:
    """AC-DL2: from_dict then to_dict gives the same JSON, keys in the same order."""
    data = json.loads(path.read_text())
    assert json.dumps(IncidentReport.from_dict(data).to_dict(), indent=2) == json.dumps(data, indent=2)


def test_ac_dl4_an_old_report_without_steps_or_metrics_loads_with_them_empty() -> None:
    """AC-DL4: missing optional parts default to empty, unknown keys are dropped."""
    data = json.loads((SAMPLES[0]).read_text())
    for key in ("steps", "metrics", "severity"):
        data.pop(key, None)
    data["unknown_key"] = 1
    rep = IncidentReport.from_dict(data)
    assert rep.steps == [] and rep.metrics == [] and rep.severity == ""
    assert "unknown_key" not in rep.to_dict()
