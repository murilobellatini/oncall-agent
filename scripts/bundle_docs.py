#!/usr/bin/env python3
"""Bundle the repo documentation and source into one text file (markdown content) for NotebookLM.

Usage: python scripts/bundle_docs.py [out_dir]     default out_dir: a temp folder, never inside the repo.
The file is named oncall-agent-solution-v<VERSION>.txt and its title carries the version.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC_GLOBS = [
    "README.md",
    "AGENTS.md",
    "CONSTITUTION.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "docs/**/*.md",
    "specs/**/*.md",
    ".claude/skills/**/*.md",
    "docs/sample-runs/*.txt",
]
CODE_GLOBS = ["src/**/*.py", "run.py", "scripts/*.py", "scripts/*.sh", ".github/workflows/*.yml"]
LANGS = {".py": "python", ".sh": "bash", ".yml": "yaml"}
SKIP_PARTS = {".venv", "node_modules", "__pycache__", ".git", ".env"}


def keep(root: Path, path: Path) -> bool:
    """Say whether a path is a file worth bundling (not a cache, virtualenv or secret)."""
    return path.is_file() and not SKIP_PARTS & set(path.relative_to(root).parts)


def collect(root: Path, globs: list[str]) -> list[Path]:
    """Return the unique files matching the globs, skipping caches, virtualenvs and secrets."""
    found = {p: None for pattern in globs for p in sorted(root.glob(pattern)) if keep(root, p)}
    return list(found)


def section(root: Path, path: Path) -> str:
    """Return one file as a titled section: markdown as is, code in a fenced block."""
    rel = path.relative_to(root)
    body = path.read_text(encoding="utf-8", errors="replace").rstrip()
    if path.suffix == ".md":
        return f"\n\n---\n\n## FILE: {rel}\n\n{body}\n"
    return f"\n\n---\n\n## FILE: {rel}\n\n```{LANGS.get(path.suffix, 'text')}\n{body}\n```\n"


def commit_of(root: Path) -> str:
    """Return the short commit id of the checkout, or 'unknown' without git."""
    run = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return run.stdout.strip() or "unknown"


def build(root: Path, out_dir: Path) -> Path:
    """Write the bundle into out_dir and return its path. Refuses a folder inside the repo."""
    root, out_dir = root.resolve(), out_dir.resolve()
    if out_dir == root or root in out_dir.parents:
        raise ValueError(f"{out_dir} is inside the repo, choose a folder outside it")
    version = (root / "VERSION").read_text().strip()
    parts = [
        f"# OnCall Agent: full solution, version {version}\n\n"
        f"This file is the current solution at version {version} (commit {commit_of(root)}). "
        "It holds all documentation first (rules, specs, decisions, skills, docs), "
        "then the source code and workflows. The code is the single source of truth.\n"
    ]
    parts += [section(root, p) for p in collect(root, DOC_GLOBS)]
    parts.append("\n\n---\n\n# SOURCE CODE AND WORKFLOWS\n")
    parts += [section(root, p) for p in collect(root, CODE_GLOBS)]
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"oncall-agent-solution-v{version}.txt"
    out.write_text("".join(parts), encoding="utf-8")
    return out


def main(argv: list[str]) -> int:
    """Write the bundle and print its path and size."""
    out_dir = Path(argv[0]) if argv else Path(tempfile.gettempdir()) / "oncall-agent-bundle"
    try:
        out = build(ROOT, out_dir)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2
    print(f"{out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
