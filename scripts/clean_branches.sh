#!/usr/bin/env bash
# Delete local branches whose pull request is merged or closed. Run from the repo root.
set -euo pipefail
git fetch --prune
current=$(git branch --show-current)
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  [ "$b" = main ] && continue
  [ "$b" = "$current" ] && continue
  state=$(gh pr list --head "$b" --state all --json state --jq '.[0].state // "NONE"')
  if [ "$state" = "MERGED" ] || [ "$state" = "CLOSED" ]; then
    git branch -D "$b"
  else
    echo "kept $b ($state)"
  fi
done
