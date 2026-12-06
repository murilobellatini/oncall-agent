"""What is not core stays out of the repo (SPEC-v0.76.0, no network, no cost)."""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DELETED = (
    "specs/mocks",
    "specs/planned",
    "tests/fixtures/spec_before_split.md",
    ".github/ci-budget.json",
    "tests/unit/test_bundle_docs.py",
    "tests/unit/test_ci_cost.py",
    *(
        f"scripts/{n}.py"
        for n in ("backfill_steps", "bundle_docs", "precheck", "show_report", "journey", "ci_cost", "ci_explain")
    ),
)
FOLDED = (
    "make_banners",
    "check_docstrings",
    "check_nesting",
    "check_legacy_names",
    "check_go_gate",
    "check_close_gate",
    "check_open_items",
    "board_names",
    "close_gate",
    "check_releases",
    "release_tag",
    "release_notes",
    "check_commit_msg",
    "check_links",
    "check_spec_pair",
    "trace_report",
    "check_run",
    "check_typed_shapes",
    "merge_queue",
    "sync_board",
    "set_models",
    "make_diagrams",
    "make_deck",
    "check_slides",
    "regen_samples",
    "regen_golden",
    "benchmark",
    "add_scenario",
)
NAMES = (
    "backfill_steps",
    "bundle_docs",
    "precheck",
    "show_report",
    "spec_before_split",
    "scripts/journey.py",
    "ci_cost",
    "ci_explain",
    "ci-budget",
)
HISTORY = ("CHANGELOG.md", "docs/traceability.md", "tests/unit/test_repo_clean.py")


def live_text_files() -> list[str]:
    """Tracked files that name paths today: not the changelog, the generated report or per-release history."""
    cmd = ["git", "ls-files", "-c", "-o", "--exclude-standard"]
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    skip = lambda p: p in HISTORY or p.startswith(("specs/releases/", "runs/", ".venv/", "docs/site/"))  # noqa: E731
    return [p for p in out.stdout.splitlines() if (ROOT / p).is_file() and not skip(p) and not p.endswith(".pyc")]


def test_deleted_paths_are_gone() -> None:
    """AC-RC1: the dead scripts, the mocks, the planned spec, the migration fixture and its test are not on disk."""
    assert [p for p in DELETED if (ROOT / p).exists()] == []


def test_no_live_file_names_a_deleted_script() -> None:
    """AC-RC2: no live Markdown, workflow, hook, skill, script or test names a deleted path or a gone `dev.sh` verb."""
    hits = []
    for rel in live_text_files():
        try:
            text = (ROOT / rel).read_text()
        except UnicodeDecodeError:
            continue
        names = (*NAMES, "specs/planned", "specs/mocks", *(f"scripts/{n}" for n in FOLDED))
        hits += [f"{rel}: {n}" for n in names if n in text]
        hits += [f"{rel}: dev.sh {v}" for v in ("report", "bundle") if f"dev.sh {v}" in text]
    assert hits == []


def test_journey_verb_calls_the_module_not_a_wrapper() -> None:
    """AC-RC3: `dev.sh journey` runs `python -m incident_agent.journey.cli`; the wrapper script is gone."""
    got = subprocess.run(
        [str(ROOT / "scripts" / "dev.sh"), "journey", "--help"],
        capture_output=True,
        text=True,
        env={**os.environ, "DEV_DRY": "1"},
        cwd=ROOT,
    )
    assert got.returncode == 0 and "-m incident_agent.journey.cli --help" in got.stdout
    assert not (ROOT / "scripts" / "journey.py").exists()


def test_usage_lists_no_removed_verb() -> None:
    """AC-RC3: the `dev.sh` usage text drops `report` and `bundle` and keeps the rest."""
    text = (ROOT / "scripts" / "dev.sh").read_text()
    usage = text.split("cat <<'USAGE'\n", 1)[1].split("\nUSAGE", 1)[0]
    assert "  report " not in usage and "  bundle " not in usage
    verbs = ("run ", "test", "check", "scenarios", "journey", "samples", "golden", "benchmark")
    assert all(f"  {v}" in usage for v in verbs)


SUBFOLDERS = {
    "lib": {"ui.sh"},
    "hooks": {"commit-msg", "install-hooks.sh", "post-merge", "pre-commit", "pre-push"},
    "checks": {
        "check_code.py", "check_commit_msg.py", "check_links.py", "check_run.py", "check_spec_pair.py",
        "check_typed_shapes.py", "gates.py", "trace_report.py",
    },
    "board": {"clean_branches.sh", "merge_queue.py", "set_models.py", "sync_board.py"},
    "ci": {"main_failure.py", "nightly_issue.py", "publish_pi.sh", "releases.py", "version_clash.py"},
    "generators": {"banners.json", "make_diagrams.py"},
    "deck": {"check_slides.py", "make_deck.py"},
    "runs": {"add_scenario.py", "benchmark.py", "regen_golden.py", "regen_samples.py"},
}  # fmt: skip


def listed(folder: Path) -> set[str]:
    """Names in a folder, without the Python cache."""
    return {p.name for p in folder.iterdir() if p.name != "__pycache__"}


def test_scripts_top_holds_only_dev_and_readme_and_the_rest_sits_in_folders() -> None:
    """AC-RC2: `scripts/` has `dev.sh` and `README.md` at the top; every other script is in its folder."""
    scripts = ROOT / "scripts"
    assert listed(scripts) == {"dev.sh", "README.md", *SUBFOLDERS}
    assert [f for f, names in SUBFOLDERS.items() if listed(scripts / f) != names] == []


def test_every_script_has_a_caller() -> None:
    """AC-RC2: CI, a hook, `dev.sh`, a skill, a test or another doc names every script file."""
    skip = ("scripts/README.md", "tests/unit/test_repo_clean.py")
    blob = "\n".join((ROOT / p).read_text(errors="ignore") for p in live_text_files() if p not in skip)
    lonely = [
        f"{d}/{n}" for d, names in SUBFOLDERS.items() for n in names if d not in ("hooks", "lib") and n not in blob
    ]
    assert lonely == []
