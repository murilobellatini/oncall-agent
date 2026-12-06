#!/usr/bin/env bash
# Delete local branches whose pull request is merged or closed. Run from the repo root.
# Usage: scripts/board/clean_branches.sh [--dry-run]   (a dry run only prints what it would delete)
set -euo pipefail
. "$(dirname "$0")/../lib/ui.sh"
dry=${1:-}
step clean branches
if git fetch --prune 2>/dev/null; then ok "fetch and prune"; else fail "fetch and prune"; fi
current=$(git branch --show-current)
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  [ "$b" = main ] && continue
  [ "$b" = "$current" ] && continue
  state=$(gh pr list --head "$b" --state all --json state --jq '.[0].state // "NONE"')
  if [ "$state" = "MERGED" ] || [ "$state" = "CLOSED" ]; then
    if [ "$dry" = "--dry-run" ]; then ok "$b: would delete ($state)"
    elif git branch -D "$b" >/dev/null; then ok "$b: deleted ($state)"
    else fail "$b: delete failed"; fi
  else
    warn "$b: kept ($state)"
  fi
done
summary
