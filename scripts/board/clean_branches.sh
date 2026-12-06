#!/usr/bin/env bash
case "${1:-}" in -h | --help) printf 'Usage: %s [args]\n' "$0"; sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac  # help runs nothing
# After a pull: for each branch whose pull request is merged or closed, remove its clean worktree, then delete the branch.
# Never forces: dirty worktrees, open pull requests, branches without one, and branches git will not safe-delete all stay.
# Usage: scripts/board/clean_branches.sh [--dry-run]   (a dry run only prints what it would do)
set -uo pipefail
. "$(dirname "$0")/../lib/ui.sh"
dry=${1:-}
step clean branches
if git fetch --prune 2>/dev/null; then ok "fetch and prune"; else warn "fetch and prune skipped"; fi

# worktree_of <branch>: the path of the worktree that has the branch checked out, or nothing.
worktree_of() {
  git worktree list --porcelain | awk -v b="refs/heads/$1" '/^worktree /{p=substr($0,10)} $1=="branch" && $2==b{print p}'
}

# remove_worktree <path> <branch>: remove a clean worktree; return 1 (after a warning) when it must stay.
remove_worktree() {
  if [ -n "$(git -C "$1" status --porcelain 2>/dev/null)" ]; then warn "$2: kept, worktree has uncommitted changes"; return 1; fi
  if [ "$dry" = "--dry-run" ]; then return 0; fi
  if git worktree remove "$1" 2>/dev/null; then return 0; fi
  warn "$2: kept, git refused to remove the worktree $1"; return 1
}

# delete_branch <branch> <state>: the safe delete only; git refuses a branch with commits main does not have.
delete_branch() {
  if [ "$dry" = "--dry-run" ]; then ok "$1: would delete ($2)"
  elif git branch -d "$1" >/dev/null 2>&1; then ok "$1: deleted ($2)"
  else warn "$1: kept, git refused the safe delete (commits not in main)"; fi
}

current=$(git branch --show-current)
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  [ "$b" = main ] && continue
  [ "$b" = "$current" ] && continue
  state=$(gh pr list --head "$b" --state all --json state --jq '.[0].state // "NONE"')
  if [ "$state" != "MERGED" ] && [ "$state" != "CLOSED" ]; then warn "$b: kept ($state)"; continue; fi
  wt=$(worktree_of "$b")
  if [ -n "$wt" ] && ! remove_worktree "$wt" "$b"; then continue; fi
  delete_branch "$b" "$state"
done
summary
