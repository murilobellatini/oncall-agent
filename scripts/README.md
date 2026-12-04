---
type: Index
title: Scripts index
description: Tooling: checks, generators, hooks, publish.
---
# Scripts: tooling for checks, generators, hooks and publishing

Run through `scripts/dev.sh` where it exists.

- `check_*.py`: the rules of `CONSTITUTION.md` as checks
- `make_*.py`: generators for banners, diagrams, the deck and the playground (write to `docs/assets/` and `docs/site/`)
- `hooks/`: versioned git hooks, installed by `install-hooks.sh`
- `publish_pi.sh`: copies `docs/site/` and `docs/assets/` to the Pi site (`--dry-run` to check)
- `merge_queue.py`, `sync_board.py`, `release_tag.py`: the delivery flow
- `check_close_gate.py`: the close rules; the `ci.yml` step runs it on the issues a pull request closes (`--text`)
- `precheck.py`: a few REST calls that end the merge queue and board sync early when no PR is ready and no card is pending
- `ci_cost.py`: prints the billed CI minutes per workflow and fails when `.github/ci-budget.json` is broken (`--measure` counts real runs)
