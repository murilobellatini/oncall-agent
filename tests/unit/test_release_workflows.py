"""The release workflows and where the check runs (specs/releases/SPEC-v0.31.0.md RT1, RT4, RT6)."""

from pathlib import Path

ROOT = Path(__file__).parents[2]
FLOWS = ROOT / ".github" / "workflows"


def test_tag_step_runs_on_main_and_starts_the_release() -> None:
    """ci.yml tags on push to main and starts release.yml; release.yml keeps its tag trigger (AC-RT1.4, AC-K3.3)."""
    tag = (FLOWS / "ci.yml").read_text()
    assert "branches: [main]" in tag and "scripts/ci/releases.py tag --apply" in tag
    assert not (FLOWS / "tag.yml").exists()
    release = (FLOWS / "release.yml").read_text()
    assert "workflow_dispatch" in release and "inputs.tag" in release
    assert 'tags: ["v*"]' in release


def test_check_runs_in_ci_pre_push_and_after_tagging() -> None:
    """check_releases runs in a ci.yml step, in pre-push and after the tag step on main (AC-RT4.6)."""
    assert "releases.py check --base" in (FLOWS / "ci.yml").read_text()
    assert "releases.py check" in (ROOT / "scripts" / "hooks" / "pre-push").read_text()
    ci = (FLOWS / "ci.yml").read_text()
    assert ci.index("releases.py tag --apply") < ci.index("releases.py check --remote")
