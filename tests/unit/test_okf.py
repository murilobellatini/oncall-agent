"""Every markdown file carries Open Knowledge Format front matter: a non-empty `type` and a title or description.

Exempt (with reasons): the GitHub landing README (front matter renders as a table there) and the three
tool-specific instruction files whose format is fixed by their tool.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXEMPT = {"README.md", "CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"}


def markdown_files() -> list[Path]:
    """Markdown files."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout.split()
    return [ROOT / p for p in out if p not in EXEMPT]


def front_matter(path: Path) -> dict[str, str]:
    """Front matter."""
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(), re.S)
    return dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M)) if m else {}


def test_every_markdown_file_has_okf_front_matter():
    """Check that every markdown file has okf front matter."""
    bad = []
    for path in markdown_files():
        fm = front_matter(path)
        if not fm.get("type") or not (fm.get("title") or fm.get("description") or fm.get("name")):
            bad.append(str(path.relative_to(ROOT)))
    assert not bad, f"missing OKF front matter (type + title/description): {bad}"
