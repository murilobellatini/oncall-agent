#!/usr/bin/env python3
"""Check that repo links in a text (issue, pull request, comment) really exist.

Usage: python scripts/checks/check_links.py --text "..."      or   python scripts/checks/check_links.py <file>
Rule: a link to a file must name a branch that has the file. Files that exist only on a
branch are linked as blob/<branch>/<path> until merged; blob/main works only after the merge.
Checks files, folders, issues and pull requests of this repo through the GitHub API (needs gh).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = "murilobellatini/oncall-agent"
FILE_LINK = re.compile(rf"https://github\.com/{REPO}/(?:blob|tree)/([^\s)\]]+)")
ITEM_LINK = re.compile(rf"https://github\.com/{REPO}/(?:issues|pull)/(\d+)")


def find_links(text: str) -> list[str]:
    """Return the API paths to check for every repo link in the text."""
    paths = [f"repos/{REPO}/issues/{n}" for n in ITEM_LINK.findall(text)]
    for ref_and_path in FILE_LINK.findall(text):
        ref_and_path = ref_and_path.split("#")[0].rstrip(".,;:")
        paths.append(ref_and_path)
    return list(dict.fromkeys(paths))


def exists(path: str) -> bool:
    """True when GitHub knows the issue, or the file exists on its branch."""
    if path.startswith("repos/"):
        return _gh(path)
    parts = path.split("/")
    # Branch names can hold slashes (fix/topic): try the longest branch first.
    for cut in range(len(parts) - 1, 0, -1):
        ref, file = "/".join(parts[:cut]), "/".join(parts[cut:])
        if _gh(f"repos/{REPO}/contents/{file}?ref={ref}"):
            return True
    return False


def _gh(api_path: str) -> bool:
    """Gh."""
    done = subprocess.run(["gh", "api", api_path], capture_output=True, text=True, check=False)
    return done.returncode == 0


def main(argv: list[str]) -> int:
    """Main."""
    if len(argv) >= 2 and argv[0] == "--text":
        text = argv[1]
    elif argv:
        text = Path(argv[0]).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    broken = [p for p in find_links(text) if not exists(p)]
    for p in broken:
        print(f"broken link: {p}")
    if broken:
        print("Link to the branch that has the file (blob/<branch>/...), or merge first.")
    return 1 if broken else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
