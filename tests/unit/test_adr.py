"""Checks the ADRs in docs/adr/: format, migration, links, skill and constitution."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ADR_DIR = ROOT / "docs" / "adr"
NAME = re.compile(r"^(\d{4})-[a-z0-9]+(-[a-z0-9]+)*\.md$")
STATUS = re.compile(r"^\*\*Status:\*\* (Proposed|Accepted|Superseded by \d{4})( \||$)", re.M)
SECTIONS = ("Status", "Context", "Decision", "Consequences")
OLD_TITLES = [
    "raw tool-calling loop",
    "one agent",
    "guardrails in code",
    "harness verifies",
    "harness writes",
    "rollback before restart",
    "page is a floor",
    "rationale",
    "model fallback chain",
    "deterministic sim",
]


def adr_files() -> list[Path]:
    """Return the numbered ADR files, sorted."""
    return sorted(p for p in ADR_DIR.glob("*.md") if p.name[:4].isdigit())


def problems(name: str, text: str) -> list[str]:
    """Return what is wrong with one ADR text, naming the file."""
    found = []
    if not NAME.match(name):
        found.append(f"{name}: bad file name")
    for heading in ("Context", "Decision", "Consequences"):
        if f"## {heading}" not in text:
            found.append(f'{name}: missing heading "{heading}"')
    if not STATUS.search(text):
        found.append(f'{name}: missing or bad "Status"')
    if len(text.splitlines()) > 30:
        found.append(f"{name}: more than 30 lines")
    return found


def duplicate_numbers(names: list[str]) -> list[str]:
    """Return a message per number that two or more files share."""
    seen: dict[str, list[str]] = {}
    for n in names:
        seen.setdefault(n[:4], []).append(n)
    return [f"{' and '.join(v)} share number {k}" for k, v in seen.items() if len(v) > 1]


def test_adr_files_exist():
    """Check that the 12 migrated ADRs exist."""
    assert len(adr_files()) >= 12


@pytest.mark.parametrize("path", adr_files(), ids=lambda p: p.name)
def test_adr_format(path):
    """Check name, headings, status and length of each ADR (AC-A1.1 to AC-A1.3)."""
    assert problems(path.name, path.read_text()) == []


def test_adr_numbers_unique_and_gapless():
    """Check that numbers are unique and have no gaps (AC-A1.4, AC-A5.2)."""
    names = [p.name for p in adr_files()]
    assert duplicate_numbers(names) == []
    assert [int(n[:4]) for n in names] == list(range(1, len(names) + 1))


def test_checker_fails_on_missing_heading():
    """Check that a missing heading is reported with file and heading (AC-A5.1)."""
    bad = "# 0007 X\n\n**Status:** Accepted\n\n## Context\nx\n\n## Decision\nx\n"
    assert problems("0007-x.md", bad) == ['0007-x.md: missing heading "Consequences"']


def test_checker_fails_on_bad_name_status_and_length():
    """Check the failure paths for name, status and length."""
    assert problems("7-x.md", "## Context\n## Decision\n## Consequences\n")
    assert any("Status" in p for p in problems("0001-x.md", "## Context\n## Decision\n## Consequences\n"))
    long = "**Status:** Accepted\n## Context\n## Decision\n## Consequences\n" + "x\n" * 40
    assert any("30 lines" in p for p in problems("0001-x.md", long))


def test_checker_fails_on_duplicate_number():
    """Check that two files with one number are both named (AC-A5.2)."""
    msg = duplicate_numbers(["0004-a.md", "0004-b.md", "0005-c.md"])
    assert msg == ["0004-a.md and 0004-b.md share number 0004"]


def test_old_decisions_migrated():
    """Check that each of the ten old decisions has an ADR with its rejected option (AC-A2.1)."""
    titles = [next(x for x in p.read_text().splitlines() if x.startswith("# ")).lower() for p in adr_files()[:10]]
    for key, title in zip(OLD_TITLES, titles, strict=False):
        assert key.split()[0] in title, f"{key} not in {title}"
    for p in adr_files()[:10]:
        assert "Rejected" in p.read_text(), f"{p.name}: no rejected option"


def test_gemini_and_build_or_buy_adrs():
    """Check that ADR 0011 and 0012 exist (AC-A2.2)."""
    assert "gemini" in (ADR_DIR / adr_files()[10].name).read_text().lower()
    assert "buy" in adr_files()[11].read_text().lower() or "adopt" in adr_files()[11].read_text().lower()


def test_decisions_md_gone_and_unlinked():
    """Check that docs/decisions.md is gone and nothing links to it (AC-A2.3)."""
    assert not (ROOT / "docs" / "decisions.md").exists()
    skip = {"CHANGELOG.md", "test_adr.py", "traceability.md"}
    files = [p for d in ("docs", "specs", "src", "tests", ".claude", "scripts") for p in (ROOT / d).rglob("*")]
    for p in files:
        scanned = p.is_file() and p.suffix in {".md", ".html", ".py", ".js"} and p.name not in skip
        excluded = "fixtures" in p.parts or ("releases" in p.parts and "0.17.0" in p.name)
        if scanned and not excluded:
            assert "decisions.md" not in p.read_text(errors="ignore"), f"{p} links decisions.md"
    assert "decisions.md" not in (ROOT / "README.md").read_text()


def test_index_lists_every_adr():
    """Check that the index lists each ADR and holds assumptions and out of scope (AC-A2.4)."""
    text = (ADR_DIR / "README.md").read_text()
    for p in adr_files():
        assert p.name in text, f"{p.name} not in index"
    assert "## Assumptions" in text and "## Out of scope" in text
    assert (ADR_DIR / "TEMPLATE.md").exists()


def test_readmes_link_index():
    """Check that README.md and docs/README.md link the ADR index (AC-A3.1)."""
    assert "docs/adr/README.md" in (ROOT / "README.md").read_text()
    assert "adr/README.md" in (ROOT / "docs" / "README.md").read_text()


def test_deck_chips_link_adrs():
    """Check that the deck decision chips link docs/adr (AC-A3.2)."""
    deck = (ROOT / "docs" / "site" / "deck.html").read_text()
    assert "docs/adr/" in deck and "decisions.md" not in deck


def test_skill_decide_writes_adr():
    """Check that the skill decide records an ADR (AC-A4.1)."""
    text = (ROOT / ".claude" / "skills" / "decide" / "SKILL.md").read_text()
    assert text.count("docs/adr/NNNN-title.md") >= 2 and "decisions.md" not in text


def test_constitution_has_adr_rule():
    """Check that the constitution makes every decision an ADR and maps its check (AC-A4.2)."""
    text = (ROOT / "CONSTITUTION.md").read_text()
    assert "every decision is an ADR" in text and "tests/unit/test_adr.py" in text


def test_journey_adr_and_mock():
    """Check ADR 0014, its landscape note, the Pi-hosted mock and the publish step (AC-J1.1, AC-J2.1, AC-J2.2)."""
    assert (ADR_DIR / "0014-incident-report-journey.md").exists()
    assert (ADR_DIR / "landscape-incident-report.md").exists()
    assert "Interview_Assignment.pdf" in (ADR_DIR / "0014-incident-report-journey.md").read_text()
    mock = ROOT / "docs" / "site" / "mocks" / "journey"
    assert all((mock / n).exists() for n in ("index.html", "report.html", "issue.html"))
    assert "docs/site/mocks" in (ROOT / "scripts" / "ci/publish_pi.sh").read_text()


def test_adr_0015_benchmark_in_files():
    """AC-BM6.2: ADR 0015 says why no tracking tool, that the judge is advisory and when to revisit; it is Accepted."""
    text = (ADR_DIR / "0015-benchmark-in-files-no-tracking-tool.md").read_text()
    assert "**Status:** Accepted" in text
    assert "Rejected: Weights and Biases" in text and "advisory" in text and "Revisit when" in text
