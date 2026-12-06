#!/usr/bin/env python3
"""Fail on new untyped dict-list shapes and bare magic strings in the typed layers.

Usage: python scripts/checks/check_typed_shapes.py [--list]   (--list ignores the allowlist and prints every hit)
Rules, stated once in CONSTITUTION.md ("Typed words and shapes"):
- shape: a `list[dict[...]]` annotation; use a dataclass.
- word: a string equal to a fixed word of `src/incident_agent/words.py` (RESOLVED, P1 ...); use the enum.
Plain English words of the enums (read, action, high ...) are not checked. Each allowlist entry says why its file keeps
the pattern; an entry with no hit left is stale and fails.
"""

from __future__ import annotations

import ast
import importlib.util
import re
import sys
from enum import StrEnum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / "src" / "incident_agent"
LAYERS = ("core", "safety", "sim", "tools", "report", "llm")
WORDS_FILE = PKG / "words.py"
ALLOW: dict[str, str] = {
    "src/incident_agent/report/schema.py": "the saved report keeps its JSON form: dicts and lists",
    "src/incident_agent/llm/gemini.py": "the Gemini wire format is a dict",
    "src/incident_agent/llm/scripted.py": "the scripted model answers in the Gemini wire format",
    "src/incident_agent/tools/registry.py": "function declarations are the model's wire format",
    "src/incident_agent/tools/read_tools.py": "tool returns are the model's wire format; runbooks are keyed by name",
    "src/incident_agent/core/agent.py": "the model conversation history is a list of Gemini dicts",
}
MAX_ALLOW = 8
PLAIN_WORD = re.compile(r"^[a-z]+$")


def fixed_words() -> set[str]:
    """The checked words: values of every StrEnum in words.py, except plain lowercase English words."""
    spec = importlib.util.spec_from_file_location("incident_words", WORDS_FILE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {WORDS_FILE}")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("incident_words", module)
    spec.loader.exec_module(module)
    found: set[str] = set()
    for obj in vars(module).values():
        if isinstance(obj, type) and issubclass(obj, StrEnum) and obj is not StrEnum:
            found |= {m.value for m in obj if not PLAIN_WORD.match(m.value)}
    return found


def _docstrings(tree: ast.AST) -> set[int]:
    """The ids of the string nodes that are docstrings."""
    owners = [
        n for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    firsts = [n.body[0] for n in owners if n.body]
    return {id(f.value) for f in firsts if isinstance(f, ast.Expr) and isinstance(f.value, ast.Constant)}


def _is_dict_list(node: ast.AST) -> bool:
    """True for a `list[dict]` or `list[dict[...]]` annotation."""
    if not (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "list"):
        return False
    inner = node.slice
    inner = inner.value if isinstance(inner, ast.Subscript) else inner
    return isinstance(inner, ast.Name) and inner.id == "dict"


def _annotations(tree: ast.AST) -> list[ast.AST]:
    """Every annotation in the module: variables, arguments and return types."""
    found: list[ast.AST] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.AnnAssign) or isinstance(node, ast.arg) and node.annotation:
            found.append(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.returns:
            found.append(node.returns)
    return found


def check_source(source: str, name: str, words: set[str]) -> list[str]:
    """Return 'name:line: rule message' for each dict-list annotation and bare fixed word in the source."""
    tree = ast.parse(source)
    hits = [
        f"{name}:{a.lineno}: shape list[dict] annotation, use a dataclass"
        for a in _annotations(tree)
        if any(_is_dict_list(n) for n in ast.walk(a))
    ]
    docs = _docstrings(tree)
    strings = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    hits += [
        f"{name}:{n.lineno}: word {n.value!r} is a fixed word, use the enum of words.py"
        for n in strings
        if id(n) not in docs and n.value in words
    ]
    return sorted(hits, key=lambda h: int(h.split(":")[1]))


def layer_files(root: Path = ROOT) -> list[Path]:
    """The files the check covers: the typed layers of the package and run.py."""
    files = [p for layer in LAYERS for p in sorted((root / "src" / "incident_agent" / layer).rglob("*.py"))]
    return files + [root / "run.py"]


def check_repo(root: Path = ROOT, allow: dict[str, str] | None = None, use_allow: bool = True) -> list[str]:
    """All hits of the repo; allowlisted files are skipped, and a stale allowlist entry is a hit."""
    allow = ALLOW if allow is None else allow
    words = fixed_words()
    out: list[str] = []
    seen: set[str] = set()
    for path in layer_files(root):
        rel = path.relative_to(root).as_posix()
        hits = check_source(path.read_text(encoding="utf-8"), rel, words)
        if hits and rel in allow and use_allow:
            seen.add(rel)
            continue
        out += hits
    if len(allow) > MAX_ALLOW:
        out.append(f"allowlist: {len(allow)} entries, at most {MAX_ALLOW}")
    if use_allow:
        out += [f"allowlist: {p} has no hit left, remove it" for p in allow if p not in seen]
    return out


def main(argv: list[str]) -> int:
    """Print every hit and return 1 when there is any."""
    listing = "--list" in argv
    found = check_repo(use_allow=not listing)
    for line in found:
        print(line)
    if found and not listing:
        print(f"{len(found)} untyped shape(s) or bare word(s).")
    return 1 if found and not listing else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
