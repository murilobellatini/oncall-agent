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


def _step(text: str, name: str) -> str:
    """Return the text of the workflow step whose name contains `name`, up to the next step."""
    return text.split(name, 1)[1].split("- name:", 1)[0]


def test_tag_step_uses_the_board_token_with_a_fallback() -> None:
    """The default token gets a 403 on workflow commits, so the tag step prefers BOARD_TOKEN (AC-TK1.1)."""
    step = _step((FLOWS / "ci.yml").read_text(), "Tag and release what is missing")
    assert "GH_TOKEN: ${{ secrets.BOARD_TOKEN || secrets.GITHUB_TOKEN }}" in step


def test_release_reads_the_tag_with_git_show_and_scripts_come_from_main() -> None:
    """Old tags have old script paths: main's scripts, the tag's files via git show (AC-TK2.1)."""
    text = (FLOWS / "release.yml").read_text()
    checkout = _step(text, "1. Check out")
    assert "ref: ${{ inputs.tag || github.ref }}" not in checkout and "ref: main" in checkout
    check = _step(text, "4. Check the tag")
    assert 'git show "$TAG:VERSION"' in check and 'git cat-file -e "$TAG:specs/releases/PRD-$TAG.md"' in check


def test_release_step_skips_an_existing_release() -> None:
    """A release that exists is skipped, not an error (AC-TK2.2)."""
    step = _step((FLOWS / "release.yml").read_text(), "7. Publish")
    assert 'gh release view "$TAG"' in step and step.index("gh release view") < step.index("gh release create")
