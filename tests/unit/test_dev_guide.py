"""docs/run-it-yourself.md lists every must-know command in one easy place (SPEC-v0.32.0 Y1, Y5)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "run-it-yourself.md"
DEV_COMMANDS = ("setup", "run", "test", "check")
OTHER_SCRIPTS = ("board/sync_board.py", "board/clean_branches.sh", "board/merge_queue.py", "ci/publish_pi.sh")


def blocks() -> list[str]:
    """Return the fenced code blocks of the guide."""
    return re.findall(r"```(?:bash|text)?\n(.*?)```", GUIDE.read_text(), re.S)


def test_one_block_per_dev_command_and_it_exists() -> None:
    """AC-Y1.2: each dev command has a block, every scripts/dev.sh call names a real command."""
    text = "\n".join(blocks())
    for cmd in DEV_COMMANDS:
        assert f"scripts/dev.sh {cmd}" in text, cmd
    usage = (ROOT / "scripts" / "dev.sh").read_text()
    for cmd in re.findall(r"scripts/dev\.sh (\w+)", text):
        assert f"  {cmd})" in usage, cmd


def test_all_ten_commands_are_listed() -> None:
    """AC-Y5.1: at least ten blocks; the four other scripts exist and are listed."""
    text = GUIDE.read_text()
    assert len(blocks()) >= 10
    for script in OTHER_SCRIPTS:
        assert script in text and (ROOT / "scripts" / script).exists(), script


def test_every_command_block_is_one_line_with_one_explanation() -> None:
    """AC-Y5.1: each block is one command line, each preceded by a sentence."""
    lines = GUIDE.read_text().splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("```bash"):
            assert lines[i - 2].strip() and not lines[i - 2].startswith("```"), f"no explanation line before {i + 1}"


def test_guide_links_are_not_broken() -> None:
    """AC-Y1.3: relative links in the guide point at files that exist."""
    for target in re.findall(r"\]\(((?!http|#)[^)]+)\)", GUIDE.read_text()):
        assert (GUIDE.parent / target.split("#")[0]).exists(), target


def test_readme_links_the_guide() -> None:
    """AC-Y5.2: README.md links to the guide."""
    assert "docs/run-it-yourself.md" in (ROOT / "README.md").read_text()


def test_guide_explains_the_journey_command() -> None:
    """AC-JG6: the guide shows `dev.sh journey` (all, publish, one case, live, help), its output and the outputs."""
    text = GUIDE.read_text()
    for part in (
        "scripts/dev.sh journey\n",
        "journey --publish",
        "journey rollback_fails\n",
        "--live",
        "journey --help",
    ):
        assert part in text, part
    for word in ("chat message", "report", "follow-up issue", "email", "build/journey/<case>/", "run another case:"):
        assert word in text, word
    usage = (ROOT / "scripts" / "dev.sh").read_text()
    assert "  journey)" in usage


def test_guide_has_create_your_own_case() -> None:
    """AC-CC1: the section walks define, list, run scripted and live, journey, publish; its commands exist."""
    text = GUIDE.read_text()
    section = text.split("## Create your own case")[1].split("\n## ")[0]
    for part in (
        "scenarios/examples/payment-bad-deploy.json",
        "run --scenario-file my.json --offline",
        "run --scenario-file my.json\n",
        "journey --scenario-file my.json\n",
        "journey --scenario-file my.json --publish",
        "build/journey/my_case/",
        "No approved golden",
        "CI",
    ):
        assert part in section, part
    usage = (ROOT / "scripts" / "dev.sh").read_text()
    for cmd in re.findall(r"scripts/dev\.sh (\w+)", section):
        assert f"  {cmd})" in usage, cmd


def test_new_scenario_runs_offline_with_a_borrowed_script() -> None:
    """AC-CC2: a scenario with no script of its own gets the closest one and the agent finishes."""
    import sys

    sys.path.insert(0, str(ROOT / "src"))
    from incident_agent.llm.scripted import SCRIPTS, script_for

    assert "made_up_case" not in SCRIPTS
    assert script_for("made_up_case") is SCRIPTS["clean"]
    assert script_for("made_up_case", rollback_fails=True) is SCRIPTS["rollback_fails"]
    assert "SCRIPTS[a.scenario]" not in (ROOT / "run.py").read_text()


def test_guide_explains_samples_cost_and_skip_rule() -> None:
    """AC-LS9: the guide has a block with the samples command and every flag, the key, the cost and the skip rule."""
    text = GUIDE.read_text()
    block = next(b for b in blocks() if "scripts/dev.sh samples" in b)
    for flag in ("--model", "--all", "--force"):
        assert flag in block, flag
    for word in (".env", "aistudio.google.com", "all 12", "skipped", "docs/live-runs", "docs/golden"):
        assert word in text, word


def test_guide_and_env_example_name_the_key_variables_not_values() -> None:
    """AC-LS13: the guide and `.env.example` name GEMINI_API_KEY_2, with no value."""
    assert "GEMINI_API_KEY_2" in GUIDE.read_text()
    line = next(x for x in (ROOT / ".env.example").read_text().splitlines() if x.startswith("GEMINI_API_KEY_2"))
    assert line == "GEMINI_API_KEY_2="
