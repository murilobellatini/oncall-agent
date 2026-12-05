"""The main-branch ruleset file and its guide say what is enforced and how to apply it (AC-PM1 to AC-PM3)."""

import json
from pathlib import Path

ROOT = Path(__file__).parents[2]
RULESET = ROOT / ".github" / "main-ruleset.json"
GUIDE = ROOT / "docs" / "protect-main.md"


def rules() -> dict:
    """Return the ruleset rules keyed by their type."""
    data = json.loads(RULESET.read_text())
    return {rule["type"]: rule for rule in data["rules"]}


def test_ruleset_blocks_force_push_delete_and_direct_push() -> None:
    """AC-PM1: main is the default branch only, no delete, no force push, a pull request is required, squash only."""
    data = json.loads(RULESET.read_text())
    assert data["target"] == "branch" and data["conditions"]["ref_name"]["include"] == ["~DEFAULT_BRANCH"]
    found = rules()
    assert {"deletion", "non_fast_forward", "pull_request"} <= set(found)
    assert found["pull_request"]["parameters"]["allowed_merge_methods"] == ["squash"]


def test_ruleset_requires_only_the_ci_check() -> None:
    """AC-PM2: the single required check is `ci`, so the queue and the gates stay the only other checks."""
    checks = rules()["required_status_checks"]["parameters"]["required_status_checks"]
    assert [check["context"] for check in checks] == ["ci"]


def test_ruleset_lets_only_the_repo_admin_bypass() -> None:
    """AC-PM2: the owner token (admin) bypasses through a pull request, so the queue can still merge."""
    actors = json.loads(RULESET.read_text())["bypass_actors"]
    assert actors == [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request"}]


def test_guide_has_the_command_and_the_owner_check() -> None:
    """AC-PM3: the guide holds the exact command, why it is not applied by an agent and an owner check with a link."""
    text = GUIDE.read_text()
    assert "gh api repos/murilobellatini/oncall-agent/rulesets" in text and ".github/main-ruleset.json" in text
    assert "(owner)" in text and "https://github.com/murilobellatini/oncall-agent/rules" in text
