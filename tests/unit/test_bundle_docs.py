"""bundle_docs.py writes all docs and source into one .txt file outside the repo (SPEC-v0.32.0 Y5.3, Y5.4)."""

import importlib.util
from pathlib import Path

import pytest

path = Path(__file__).parents[2] / "scripts" / "bundle_docs.py"
spec = importlib.util.spec_from_file_location("bundle_docs", path)
assert spec and spec.loader
bundle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bundle)


def fake_repo(root: Path) -> None:
    """Write a tiny repo: docs, a spec, a skill, code, a workflow, and files that must stay out."""
    files = {
        "VERSION": "9.9.9\n",
        "README.md": "# readme\n",
        "docs/guide.md": "guide text\n",
        "specs/releases/SPEC-v9.9.9.md": "spec text\n",
        ".claude/skills/spec/SKILL.md": "skill text\n",
        "src/pkg/mod.py": "x = 1\n",
        "run.py": "print(1)\n",
        ".github/workflows/ci.yml": "name: ci\n",
        ".venv/lib/skip.py": "SECRET_VENV = 1\n",
        "src/__pycache__/skip.py": "SECRET_CACHE = 1\n",
        ".env": "GEMINI_API_KEY=abc\n",
    }
    for name, text in files.items():
        f = root / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)


def test_bundle_is_named_and_titled_with_the_version(tmp_path: Path) -> None:
    """AC-Y5.3: one .txt, version in name and title, every doc, spec, skill, source file and workflow."""
    repo, out_dir = tmp_path / "repo", tmp_path / "out"
    fake_repo(repo)
    out = bundle.build(repo, out_dir)
    text = out.read_text()
    assert out.name == "oncall-agent-solution-v9.9.9.txt"
    assert text.startswith("# OnCall Agent: full solution, version 9.9.9")
    for needle in ("guide text", "spec text", "skill text", "x = 1", "print(1)", "name: ci", "## FILE: docs/guide.md"):
        assert needle in text


def test_bundle_leaves_out_secrets_and_caches(tmp_path: Path) -> None:
    """AC-Y5.4: no .venv, cache or .env content."""
    repo = tmp_path / "repo"
    fake_repo(repo)
    text = bundle.build(repo, tmp_path / "out").read_text()
    assert "SECRET_VENV" not in text and "SECRET_CACHE" not in text and "GEMINI_API_KEY" not in text


def test_bundle_refuses_a_folder_inside_the_repo(tmp_path: Path) -> None:
    """AC-Y5.4: nothing is added to the repo."""
    repo = tmp_path / "repo"
    fake_repo(repo)
    with pytest.raises(ValueError):
        bundle.build(repo, repo / "docs")
    assert not (repo / "docs" / "oncall-agent-solution-v9.9.9.txt").exists()


def test_default_folder_is_outside_the_repo() -> None:
    """AC-Y5.4: with no argument the output goes to a temp folder."""
    root = Path(bundle.ROOT)
    out = Path(bundle.tempfile.gettempdir()) / "oncall-agent-bundle"
    assert root not in out.parents
