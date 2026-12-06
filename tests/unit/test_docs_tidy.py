"""The README quick start matches the handbook, the SDD chart is collapsed and the run guide opens by group."""

from pathlib import Path

ROOT = Path(__file__).parents[2]
README = (ROOT / "README.md").read_text()
GUIDE = (ROOT / "docs" / "run-it-yourself.md").read_text()
HANDBOOK = (ROOT / "docs" / "handbook.md").read_text()


def test_quick_start_uses_the_handbook_commands() -> None:
    """AC-DT1.1: the quick start runs through scripts/dev.sh like the handbook, and points to it."""
    start = README.split("## Quick start", 1)[1].split("## ", 1)[0]
    for command in ("scripts/dev.sh setup", "scripts/dev.sh run clean --offline"):
        assert command in start and (command in HANDBOOK or command in GUIDE), command
    assert "docs/handbook.md" in start and "docs/run-it-yourself.md" in start
    assert "./setup.sh" not in start


def test_sdd_chart_sits_in_a_collapsed_accordion() -> None:
    """AC-DT1.2: the ways-of-working chart is inside <details> without `open`."""
    chart = README.index("ways-of-working.svg")
    opened = README.rfind("<details", 0, chart)
    assert opened != -1 and README.rfind("</details>", 0, chart) < opened
    assert "<details>" in README[opened : opened + 12]


def test_run_guide_is_grouped_in_accordions_and_links_the_handbook() -> None:
    """AC-DT1.3: each group is a collapsed <details> with a summary, the handbook is linked, 28 commands are kept."""
    assert GUIDE.count("<details>") == GUIDE.count("</details>") >= 6
    assert GUIDE.count("<summary><b>") >= 6
    assert "](handbook.md)" in GUIDE
    assert GUIDE.count("```bash") >= 28
