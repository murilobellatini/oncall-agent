"""docs/tools.md covers all nine registered tools and is linked from the README and the slides."""

from pathlib import Path

from incident_agent.tools.registry import TOOLS

ROOT = Path(__file__).resolve().parents[2]


def test_tools_page_lists_every_registered_tool() -> None:
    """AC-T1.1: every tool in the registry has a row on the page, and there are nine."""
    page = (ROOT / "docs" / "tools.md").read_text()
    assert len(TOOLS) == 9
    for name in TOOLS:
        assert f"| `{name}` |" in page


def test_tools_page_is_linked_from_readme_and_slides() -> None:
    """AC-T1.2: the README and the slides both point to the page."""
    assert "docs/tools.md" in (ROOT / "README.md").read_text()
    assert "docs/tools.md" in (ROOT / "docs" / "site" / "index.html").read_text()
