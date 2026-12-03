"""The release workflows and where the check runs (specs/releases/SPEC-v0.28.0.md RT1, RT4, RT6)."""

from pathlib import Path

ROOT = Path(__file__).parents[2]
FLOWS = ROOT / ".github" / "workflows"


def test_tag_workflow_runs_on_main_and_starts_the_release() -> None:
    """tag.yml runs on push to main and starts release.yml; release.yml keeps its tag trigger (AC-RT1.4)."""
    tag = (FLOWS / "tag.yml").read_text()
    assert "branches: [main]" in tag and "scripts/release_tag.py" in tag
    release = (FLOWS / "release.yml").read_text()
    assert "workflow_dispatch" in release and "inputs.tag" in release
    assert 'tags: ["v*"]' in release


def test_check_runs_in_ci_pre_push_and_after_tagging() -> None:
    """check_releases runs in CI job releases, in pre-push and as the last step of tag.yml (AC-RT4.6)."""
    assert "check_releases.py" in (FLOWS / "ci.yml").read_text()
    assert "  releases:" in (FLOWS / "ci.yml").read_text()
    assert "check_releases.py" in (ROOT / "scripts" / "hooks" / "pre-push").read_text()
    assert "check_releases.py --remote" in (FLOWS / "tag.yml").read_text()
