---
name: bundle-release
type: Skill
description: Ship several cards as one compatible release, with a strict merge order, few parallel agents and night retries. Use when the owner moves many cards to In Development at once or wants a deadline release.
---
# bundle-release: many cards, one release, retried until done

Each card is its own PR; together they make one release that works. The owner moves the cards, you plan and run.

## Plan (before any agent starts)
1. List the cards in In Development and their `Models:` lines (skill `pick-model`).
2. Rank by the goal of the release. The most important card goes first among those it does not depend on.
3. Fix the **merge order**, one PR at a time, each green and shippable alone. Put the card that touches the most files last.
4. Give each card a version in that order and a **file owner**: two cards never edit the same files. Shared contracts (a published path, a schema) stay unchanged.
5. Write the plan to a file in the scratchpad: order, versions, owners, rules. Every agent reads it first.

## Run
- Each card: spec and build in one ready PR (`Closes #n`), tests first, merged by REST after green CI.
- At most 2 agents at once on the Pi (8 GB); one heavy job (tests, Chromium) each. Spec-only work may overlap, builds follow the order.
- On a version clash take the next free one; never force. A card never moves columns by hand; `sync_board.py` does it.

## Retry (so the night finishes the work)
- Schedule one-shot checks with `CronCreate`, for example 03:07 and 05:13 (avoid :00 and :30). Jobs live only while the session is open: say so.
- Each check: pull main, list which cards are merged, look at open PRs and free memory (`free -m`), restart the next card in order, retry a red or stuck PR (resume its agent with `SendMessage`). Nothing to do: one line, sleep again.
- Rate limit (GraphQL): prefer REST, wait for the reset, retry.
- An agent that fails twice on the same thing stops and reports; do not loop forever. Opus agents get 3 loops at most.

## Done
Tell the owner in one message: what merged with versions, what is left, what needs their eyes. Publishing the deck or journey stays the owner's step.
