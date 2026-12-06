"""A PR with a taken version, or a stale README banner, fails the check (fake tags and PRs, no network)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("version_clash", ROOT / "scripts" / "ci" / "version_clash.py")
assert spec and spec.loader
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)


def test_version_with_a_tag_on_main_fails() -> None:
    """AC-MC1.1: a bumped VERSION that already has a tag is named."""
    bad = vc.clash_problems("0.79.1", "0.79.0", {"v0.79.0", "v0.79.1"}, {})
    assert len(bad) == 1 and "0.79.1" in bad[0] and "tag" in bad[0]


def test_version_of_another_open_pr_fails() -> None:
    """AC-MC1.2: the same VERSION in another open PR is named with its number."""
    bad = vc.clash_problems("0.79.2", "0.79.0", {"v0.79.0"}, {158: "0.79.2", 160: "0.79.5"})
    assert len(bad) == 1 and "#158" in bad[0]


def test_free_version_and_no_bump_pass() -> None:
    """AC-MC1.3: a free version passes, and a PR that keeps main's VERSION is not a clash."""
    assert vc.clash_problems("0.79.2", "0.79.0", {"v0.79.0"}, {158: "0.79.3"}) == []
    assert vc.clash_problems("0.79.0", "0.79.0", {"v0.79.0"}, {158: "0.79.0"}) == []


def test_ci_runs_the_check_on_pull_requests() -> None:
    """AC-MC1.4: ci.yml has a pull request step that runs version_clash.py."""
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    step = ci.split("Version is free", 1)[1].split("- name:", 1)[0]
    assert "pull_request" in step and "version_clash.py check" in step


def test_banner_must_show_the_version() -> None:
    """AC-MC2.1: a stale hero banner fails and says how to fix it; the right one passes; the repo's passes."""
    svg = "<text>AI-NATIVE · SPEC-DRIVEN · v0.79.0</text>"
    assert vc.banner_problems("0.79.0", svg) == []
    bad = vc.banner_problems("0.79.3", svg)
    assert len(bad) == 1 and "make_diagrams.py --banners" in bad[0]
    assert vc.banner_problems((ROOT / "VERSION").read_text().strip(), (ROOT / vc.HERO).read_text()) == []
