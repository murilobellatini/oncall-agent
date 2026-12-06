"""Commit subjects must be readable at a glance (CONSTITUTION: readable history)."""

from importlib import util
from pathlib import Path

spec = util.spec_from_file_location(
    "ccm", Path(__file__).resolve().parents[2] / "scripts" / "checks/check_commit_msg.py"
)
assert spec and spec.loader
ccm = util.module_from_spec(spec)
spec.loader.exec_module(ccm)


def test_good_subjects_pass() -> None:
    """Check that good subjects pass."""
    for s in [
        "feat(slides): two-step landing page",
        "fix(run): create runs folder",
        "docs: explain p99",
        "Merge branch x",
    ]:
        assert ccm.problems(s) == [], s


def test_bad_subjects_fail() -> None:
    """Check that bad subjects fail."""
    long = "feat: PRD per release, quality and security gates, OKF check, narrated playground (v0.8.0)"
    for s in [long, "Update stuff", "feat: Capital start", "fix: ends with a dot.", "wip"]:
        assert ccm.problems(s), s
