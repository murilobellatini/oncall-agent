"""docs/run-it-yourself.md lists every must-know command in one easy place (SPEC-v0.32.0 Y1, Y5)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "run-it-yourself.md"
DEV_COMMANDS = ("setup", "run", "test", "check", "report", "bundle")
OTHER_SCRIPTS = ("sync_board.py", "clean_branches.sh", "merge_queue.py", "publish_pi.sh")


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
