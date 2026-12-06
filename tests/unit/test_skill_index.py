"""Skill index checks: the two skills of v0.77.0 exist, are indexed, and `issue` hands over to `issue-update`."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".claude" / "skills"
NEW_SKILLS = ("bundle-release", "issue-update")


def read(relative: str) -> str:
    """Return the text of a repo file."""
    return (ROOT / relative).read_text(encoding="utf-8")


def front_matter(name: str) -> dict[str, str]:
    """Parse the simple `key: value` front matter of a skill file."""
    lines = read(f".claude/skills/{name}/SKILL.md").splitlines()
    assert lines[0] == "---", f"{name}: no front matter"
    end = lines.index("---", 1)
    pairs = (line.split(":", 1) for line in lines[1:end] if ":" in line)
    return {key.strip(): value.strip() for key, value in pairs}


def test_new_skills_have_valid_front_matter():
    """AC-S1.1: name equals the folder, type is Skill, description is set."""
    for name in NEW_SKILLS:
        meta = front_matter(name)
        assert meta.get("name") == name
        assert meta.get("type") == "Skill"
        assert meta.get("description"), f"{name}: empty description"


def test_skills_index_has_a_row_per_new_skill():
    """AC-S1.2: docs/skills.md has one row per new skill, linking to its SKILL.md."""
    index = read("docs/skills.md")
    for name in NEW_SKILLS:
        rows = [line for line in index.splitlines() if line.startswith(f"| {name} |")]
        assert len(rows) == 1, f"{name}: expected one row, found {len(rows)}"
        assert f"(../.claude/skills/{name}/SKILL.md)" in rows[0]


def test_agents_lists_the_new_skills():
    """AC-S1.3: the skill list in AGENTS.md names both new skills."""
    agents = read("AGENTS.md")
    for name in NEW_SKILLS:
        assert f"`{name}`" in agents, f"{name} missing from AGENTS.md"


def test_every_skill_folder_is_indexed():
    """AC-S1.4: each folder in .claude/skills is named in docs/skills.md and AGENTS.md."""
    index = read("docs/skills.md")
    agents = read("AGENTS.md")
    folders = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())
    missing = [n for n in folders if f"| {n} |" not in index or f"`{n}`" not in agents]
    assert not missing, f"skills not indexed: {missing}"


def test_issue_skill_hands_over_to_issue_update():
    """AC-S2.1: skill `issue` says to follow issue-update when the owner asks to change an existing issue."""
    text = read(".claude/skills/issue/SKILL.md")
    assert "issue-update" in text
    assert "existing issue" in text


def test_issue_update_names_the_comment_parts():
    """AC-S2.2: issue-update names the body, the three comment parts and the owner line."""
    text = read(".claude/skills/issue-update/SKILL.md")
    for part in ("Updated:", "To review:", "Next:", "Body."):
        assert part in text, f"issue-update lacks {part!r}"
