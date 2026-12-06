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


def test_one_release_per_tag_at_a_time() -> None:
    """The tag push and the dispatch of the tag step share a concurrency group per tag (AC-RC2.1)."""
    text = (FLOWS / "release.yml").read_text()
    assert "group: release-${{ inputs.tag || github.ref_name }}" in text and "cancel-in-progress: false" in text


def test_publish_step_passes_when_create_loses_the_race(tmp_path: Path) -> None:
    """With a stub gh whose create fails (HTTP 422) but whose view then succeeds, step 7 exits 0 (AC-RC2.2)."""
    import subprocess

    step = _step((FLOWS / "release.yml").read_text(), "7. Publish").split("run: |\n", 1)[1]
    script = tmp_path / "step.sh"
    script.write_text(step.replace("${{ inputs.latest }}", "true"))
    (tmp_path / "PRD-v1.md").parent.mkdir(exist_ok=True)
    stub = tmp_path / "gh"
    state = tmp_path / "created"
    stub.write_text(
        f'#!/bin/bash\ncase "$2" in\n view) [ -e {state} ] && exit 0 || exit 1;;\n'
        f' create) touch {state}; echo "HTTP 422: tag_name already exists" >&2; exit 1;;\nesac\n'
    )
    stub.chmod(0o755)
    git = tmp_path / "git"
    git.write_text("#!/bin/bash\necho '# PRD v1: Title'\n")
    git.chmod(0o755)
    env = {"PATH": f"{tmp_path}:/usr/bin:/bin", "TAG": "v1"}
    done = subprocess.run(["bash", str(script)], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert "created by another run" in done.stdout


def test_release_check_accepts_a_skipped_version() -> None:
    """AC-SK1.1: the tag check passes when the tag's VERSION is equal or higher, and fails when it is lower."""
    import subprocess

    check = _step((FLOWS / "release.yml").read_text(), "4. Check the tag")
    line = next(ln.strip() for ln in check.splitlines() if ln.strip().startswith("[ "))
    for tag, have, ok in (("v0.79.7", "0.79.8", True), ("v0.79.8", "0.79.8", True), ("v0.79.9", "0.79.8", False)):
        script = f"TAG={tag}; have={have}; {line}"
        assert (subprocess.run(["bash", "-c", script], capture_output=True).returncode == 0) is ok, (tag, have)
