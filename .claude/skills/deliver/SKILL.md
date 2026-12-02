---
name: deliver
description: Deliver an approved epic in small releases, keeping the owner up to date, in isolation, with production only when approved. Use after the spec skill got a "go".
---
# deliver: small releases, always visible

Ship thin slices of an approved epic, one release at a time. The owner sees progress after every slice and can stop at any point.

## Isolation (enforced, not promised)
- One branch and one worktree per release: `git worktree add ../oncall-agent-wt/release-X.Y.Z -b release/X.Y.Z`.
- Tests cannot reach the network or a real key (`tests/conftest.py`). `.env` never leaves the owner's machine.
- `scripts/install-hooks.sh` installs a pre-push hook: red tests cannot be pushed.
- Production is off by default. Deploying needs an explicit "ship to prod" from the owner; without it, stop after the tag.

## Loop per slice
1. Write the test for the next acceptance criterion, then the code (small, `CONSTITUTION.md`).
2. Run `.venv/bin/python -m pytest -q`. All green.
3. Bump `VERSION`, add a `CHANGELOG.md` line, tag `vX.Y.Z`, commit with Conventional Commits, push, then `gh release create vX.Y.Z --notes "$(python scripts/release_notes.py vX.Y.Z)"`: notes link the PRD, epics, mocks and traceability report at that tag.
4. Tell the owner in the status format: one bold topic line, a small table `What | Status`, one **Next:** line, one question.
5. Include "what you can test now": the exact command or link.
6. If a slice changes a contract, propose it first as a breaking change and wait.

## Done
Run `scripts/trace_report.py` to refresh `docs/traceability.md` (pass or fail per criterion). Epic status updated, every AC names a passing test, scope check refreshed, release notes in `CHANGELOG.md`.
