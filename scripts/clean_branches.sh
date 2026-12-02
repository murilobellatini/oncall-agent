#!/usr/bin/env bash
# Delete local branches whose pull request is merged or closed. Run from the repo root.
# Usage: scripts/clean_branches.sh [--dry-run]   (a dry run only prints what it would delete)
set -euo pipefail
dry=${1:-}
git fetch --prune
current=$(git branch --show-current)
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  [ "$b" = main ] && continue
  [ "$b" = "$current" ] && continue
  state=$(gh pr list --head "$b" --state all --json state --jq '.[0].state // "NONE"')
  if [ "$state" = "MERGED" ] || [ "$state" = "CLOSED" ]; then
    if [ "$dry" = "--dry-run" ]; then echo "would delete $b ($state)"; else git branch -D "$b"; fi
  else
    echo "kept $b ($state)"
  fi
done
