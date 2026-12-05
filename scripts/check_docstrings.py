#!/usr/bin/env python3
"""Fail when any function, method or class has no docstring.

Usage: python scripts/check_docstrings.py [path ...]   (default: src scripts tests run.py)
The constitution says every one has a docstring, private and dunder included.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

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


def main(argv: list[str]) -> int:
    """Print each missing docstring and return 1 when there is any."""
    paths = [Path(a) for a in argv] or [Path(d) for d in DEFAULT_DIRS if Path(d).exists()]
    found = missing_in_paths(paths)
    for line in found:
        print(line)
    if found:
        print(f"{len(found)} definition(s) without a docstring.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
