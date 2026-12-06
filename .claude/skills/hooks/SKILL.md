---
name: hooks
type: Skill
description: Versioned git hooks that stop red tests from being pushed. Use when a hook fails or is slow, when installing hooks after a clone, or when adding a check.
---
# hooks: red tests cannot be pushed

Hooks live in the repo (`scripts/hooks/`), so every clone and every AI tool gets the same gate. Do not bypass them with `--no-verify`.

## Steps
1. **Install once per clone:** `scripts/hooks/install-hooks.sh`. It makes the hooks executable and sets `core.hooksPath` to `scripts/hooks`.
2. **What runs:** `scripts/hooks/pre-push` runs `scripts/dev.sh check` and `scripts/dev.sh test` (the same commands CI runs). Any failure blocks the push.
   A new worktree needs no `.venv`: `scripts/dev.sh` falls back to the main checkout's venv, and the hook calls python only through `scripts/dev.sh python`.
3. **Rhythm:** while building, run only the tests the change touches, once per batch. Commit often, push once per slice. The pre-push hook is the single full gate.
4. **Hook fails:** read the failing test, fix the cause, push again. Never edit the hook to make it pass.
5. **Hook too slow:** profile the suite first, then speed up or split slow tests. Keep the gate complete.
6. **New check:** add the command to `scripts/hooks/pre-push`, keep it offline and free, and update this skill.
7. **Secrets:** never commit `.env` or keys; tests must not reach the network or a real key.
