#!/usr/bin/env python3
"""The code rules of the constitution in one file: docstrings, nesting and legacy names.

Usage: python scripts/checks/check_code.py docstrings [path ...]   every function, method and class has a docstring
       python scripts/checks/check_code.py nesting [path ...]      no function nests blocks deeper than 2 levels
       python scripts/checks/check_code.py legacy                  no old board or column name is left in tracked files
Paths default to src scripts tests run.py. History (changelog, runs, old PRDs) is skipped by `legacy`.
"""

from __future__ import annotations

import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DIRS = ("src", "scripts", "tests", "run.py")
DEFAULT_PATHS = DEFAULT_DIRS

# ---- docstrings

DEFAULT_DIRS = ("src", "scripts", "tests", "run.py")
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def missing_in_source(source: str, name: str) -> list[str]:
    """Return 'name:line: kind identifier' for each definition in the source without a docstring."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, DEFS) and ast.get_docstring(node) is None:
            found.append(f"{name}:{node.lineno}: {type(node).__name__} {node.name}")
    return sorted(found, key=lambda s: int(s.split(":")[1]))


def missing_in_paths(paths: list[Path]) -> list[str]:
    """Return every missing docstring under the given files and folders."""
    found: list[str] = []
    for path in paths:
        files = sorted(path.rglob("*.py")) if path.is_dir() else [path]
        for file in files:
            found += missing_in_source(file.read_text(encoding="utf-8"), str(file))
    return found


def docstrings_main(argv: list[str]) -> int:
    """Print each missing docstring and return 1 when there is any."""
    paths = [Path(a) for a in argv] or [Path(d) for d in DEFAULT_DIRS if Path(d).exists()]
    found = missing_in_paths(paths)
    for line in found:
        print(line)
    if found:
        print(f"{len(found)} definition(s) without a docstring.")
    return 1 if found else 0


# ---- nesting

LIMIT = 2
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
BLOCKS = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith, ast.Match)


def depth(node: ast.AST) -> int:
    """Return the most blocks stacked inside the node, not entering nested functions or classes."""
    deepest = 0
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (*FUNCS, ast.ClassDef, ast.Lambda)):
            continue
        own = 1 if isinstance(child, BLOCKS) and not _is_elif(node, child) else 0
        deepest = max(deepest, own + depth(child))
    return deepest


def _is_elif(parent: ast.AST, child: ast.AST) -> bool:
    """Tell whether the child is an elif: the only statement in the orelse of its parent if."""
    return isinstance(parent, ast.If) and parent.orelse == [child]


def over_limit(source: str, name: str) -> list[str]:
    """Return 'name:line: function depth n, limit 2, extract a named method' per offender."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, FUNCS) and depth(node) > LIMIT:
            found.append(
                f"{name}:{node.lineno}: {node.name} depth {depth(node)}, limit {LIMIT}, extract a named method"
            )
    return sorted(found, key=lambda s: int(s.split(":")[1]))


def python_files(paths: list[Path]) -> list[Path]:
    """Expand folders to their .py files."""
    return [f for p in paths for f in (sorted(p.rglob("*.py")) if p.is_dir() else [p])]


def nesting_main(argv: list[str]) -> int:
    """Print each offender and a summary line; return 1 when there is any."""
    paths = [Path(a) for a in argv] or [Path(p) for p in DEFAULT_PATHS if Path(p).exists()]
    found: list[str] = []
    for file in python_files(paths):
        found += over_limit(file.read_text(encoding="utf-8"), str(file))
    for line in found:
        print(line)
    print(f"nesting: {'failed' if found else 'ok'}, {len(found)} over the limit")
    return 1 if found else 0


# ---- legacy names

PATTERNS = [
    r"Go \(Claude works\)",
    r"Review \(you check\)",
    r"Blocked \(unblock me\)",
    r"On-call agent: work board",
    r"\bGo column\b",
    r"\bin Go\b",
    r"\bto Go\b",
    r"\bGo gate\b",
    r"\bcards? in Go\b",
    r"\bOn Hold\b",
]
LEGACY = re.compile("|".join(PATTERNS))
SKIP = (
    "CHANGELOG.md",
    "runs/",
    "specs/releases/",
    "scripts/checks/check_code.py",
    "tests/unit/test_check_legacy_names.py",
)


def tracked_files(root: Path) -> list[str]:
    """Return the git-tracked and untracked-but-not-ignored files under root."""
    done = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    return [f for f in done.stdout.splitlines() if not f.startswith(SKIP)]


def find_hits(root: Path) -> list[str]:
    """Return `file:line: text` for every line holding an old name."""
    hits = []
    for name in tracked_files(root):
        try:
            lines = (root / name).read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        hits += [f"{name}:{n}: {line.strip()[:100]}" for n, line in enumerate(lines, 1) if LEGACY.search(line)]
    return hits


def legacy_main() -> int:
    """Print every hit and return 1 when there is one."""
    hits = find_hits(ROOT)
    for hit in hits:
        print(f"legacy name: {hit}")
    if not hits:
        print("legacy names: none left")
    return 1 if hits else 0


COMMANDS = {"docstrings": docstrings_main, "nesting": nesting_main}


def main(argv: list[str]) -> int:
    """Run the named check (docstrings, nesting or legacy) with the rest of the arguments."""
    if argv[:1] == ["legacy"]:
        return legacy_main()
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
