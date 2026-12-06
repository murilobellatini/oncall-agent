"""The sequence diagrams name real code and their links resolve (#177, SPEC-v0.81.1)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "docs" / "sequences.md"
BLOCKS = re.findall(r"```mermaid\n(sequenceDiagram.*?)```", PAGE.read_text(), re.S)


def _short(line: str) -> str:
    """The name in a participant line: the alias when there is one; a dotted module keeps its first or last part."""
    name = line.split(" as ")[-1].strip()
    if name.endswith((".py", ".sh")):
        return name.split(".")[0]
    return name if name.endswith(".json") else name.split(".")[-1]


def _names() -> set[str]:
    """Every participant name of every diagram."""
    lines = [ln for block in BLOCKS for ln in re.findall(r"^\s*participant (.+)$", block, re.M)]
    return {_short(ln) for ln in lines}


def _code() -> str:
    """The text of src, run.py and the scripts, plus their file names: where each name must appear."""
    found = [*(ROOT / "src").rglob("*.py"), ROOT / "run.py", *(ROOT / "scripts").rglob("*.*")]
    files = [f for f in found if f.is_file()]
    return "\n".join(f.read_text(errors="ignore") for f in files) + "\n" + "\n".join(f.name for f in files)


def test_page_has_seven_sequence_diagrams() -> None:
    """AC-SD1.1: seven mermaid sequence diagrams, none with more than 12 participants."""
    assert len(BLOCKS) == 7
    assert all(b.count("participant") <= 12 for b in BLOCKS)


def test_every_participant_is_real_code() -> None:
    """AC-SD1.2: each participant is a class, module, function or script found in the repo."""
    code, names = _code(), _names()
    assert len(names) > 20
    missing = sorted(n for n in names if n != "User" and n not in code)
    assert not missing, missing


def test_links_resolve_and_page_is_indexed() -> None:
    """AC-SD1.3: every relative link of the page exists, and the docs index and architecture page link it."""
    for target in re.findall(r"\]\((?!http)([^)#]+)", PAGE.read_text()):
        assert (PAGE.parent / target).exists(), target
    assert "sequences.md" in (ROOT / "docs" / "README.md").read_text()
    assert "sequences.md" in (ROOT / "docs" / "architecture.md").read_text()
