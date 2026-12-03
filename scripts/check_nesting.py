#!/usr/bin/env python3
"""Fail when any function is nested deeper than 2 levels.

Usage: python scripts/check_nesting.py [path ...]   (default: src scripts tests run.py)
Blocks are if, for, while, try, with and match. elif and else stay at the level of their if.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

DEFAULT_PATHS = ("src", "scripts", "tests", "run.py")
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


def main(argv: list[str]) -> int:
    """Print each offender and a summary line; return 1 when there is any."""
    paths = [Path(a) for a in argv] or [Path(p) for p in DEFAULT_PATHS if Path(p).exists()]
    found: list[str] = []
    for file in python_files(paths):
        found += over_limit(file.read_text(encoding="utf-8"), str(file))
    for line in found:
        print(line)
    print(f"nesting: {'failed' if found else 'ok'}, {len(found)} over the limit")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
