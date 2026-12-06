---
name: deliver
type: Skill
description: Deliver an approved spec in small releases, keeping the owner up to date, in isolation, with production only when approved. Use after the spec skill got a "go".
---
# deliver: small releases, always visible

Ship thin slices of an approved spec, one release at a time. The owner sees progress after every slice and can stop at any point.

## Backlog
Only build cards the owner moved to In Development (skill `board`); never move one there yourself. Before that, only write the PRD, spec and mock. The card moves to Acceptance after the merge; the owner moves it to Done. The pull request says `Closes #<issue>`. Issues, PRs and comments follow the skill `write-short`, with links to the PRD, spec and PR.

## Isolation (enforced, not promised)
- One branch and one worktree per release (needed when another agent works in the same repo): `git worktree add ../oncall-agent-wt/release-X.Y.Z -b release/X.Y.Z`.
- Tests cannot reach the network or a real key (`tests/conftest.py`). `.env` never leaves the owner's machine.
- `scripts/hooks/install-hooks.sh` installs a pre-push hook: red tests cannot be pushed.
- Production is off by default. Deploying needs an explicit "ship to prod" from the owner; without it, stop after the tag.

## Branch and merge

Work on `feat/<topic>` or `fix/<topic>` from `main`. Commit subjects follow `type(scope): plain words` (60 characters). Open a pull request with the same title, wait for green CI, squash-merge, pull `main`, then tag `vX.Y.Z`; the release workflow publishes the release.

## Loop per slice
1. Write the test for the next acceptance criterion, then the code (small, `CONSTITUTION.md`).
2. Test in batches: write the code for the slice, then run only the tests it touches, once, not after every edit. The full suite runs in the pre-push hook (`hooks` skill). Never in parallel with other heavy jobs.
   Commit as often as you like (local, free). Push once, when the work is ready for CI, because a push runs the tests and starts CI.
3. Bump `VERSION`, add a `CHANGELOG.md` line, tag `vX.Y.Z`, commit with Conventional Commits, push, then `gh release create vX.Y.Z --notes "$(python scripts/ci/releases.py notes vX.Y.Z)"`: notes link the PRD, spec and traceability report at that tag.
4. Tell the owner in the status format: one bold topic line, a small table `What | Status`, one **Next:** line, one question.
5. Include a "what you can test now" list: the exact command or link, one line each, so the owner is never stuck.
6. Merge only when the full tests pass and the change is low risk. Never force push. Remove the worktree after merging.
7. If a slice changes a contract, propose it first as a breaking change and wait.

## Done
Run `scripts/checks/trace_report.py` to refresh `docs/traceability.md` (pass or fail per criterion). Spec and PRD tasks ticked, every AC names a passing test, scope check refreshed, release notes in `CHANGELOG.md`.
