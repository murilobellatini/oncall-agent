---
name: decide
type: Skill
description: Write a short decision note before the owner chooses (build or not, buy, which option or direction): options, one recommendation with reasons, what we give up. Use whenever the owner faces a choice.
---
# decide: a decision note, then the owner decides

The owner decides, the AI prepares. Keep it to one page, high level, one idea per section. Check facts against the repo first and mark estimates as estimates.

## Steps
1. **Key facts.** 3 or 4 facts that frame the choice, each verified.
2. **Open questions.** 1 to 3 quick questions about the owner's limits (time, budget, risk). Ask them once.
3. **Options.** 2 to 4 options. For each: effort, risk, fit with the goal, and a stop rule (when to abandon it). Flag legal and money risks.
4. **Recommendation.** Exactly one option, with the reasons and what we give up by choosing it. Say if an option is high risk but high reward.
5. **Confirm.** End with one short question: "go with X, pick another, or drop?"
6. **Record.** After the answer, write `docs/adr/NNNN-title.md` from `docs/adr/TEMPLATE.md` (status Accepted, rejected options in Decision, cost in Consequences) and add it to the index.

## Taste
Prefer low risk, low effort, practical options with a real chance of reward, and options that just work.

## Output
A note of at most one page (`specs/decisions/NAME.md` or the chat reply), then the ADR `docs/adr/NNNN-title.md`.
