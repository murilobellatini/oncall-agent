---
name: pick-model
type: Skill
description: Choose the cheapest model that can do an issue well, for the spec and for the build, say it to the owner, run the sub-agents on it and double check while building. Use when the owner gives an issue, before specifying or building it.
---
# pick-model: the right model for the task

Cheap where the work is mechanical, strong where a mistake is costly. Models: Haiku (`haiku`), Sonnet (`sonnet`), Opus (`opus`).

## Steps
1. **Read** the issue and, if it exists, its SPEC. Do not guess from the title.
2. **Score** five things, low or high:
   - Ambiguity: are the answers and numbers already written down?
   - Blast radius: does it touch a contract, safety rules, CI or the report schema?
   - Novelty: new design, or a copy of an existing pattern?
   - Check strength: does a test or a script prove it is right?
   - Size: files and steps.
3. **Pick**, one model for the spec and one for the build:
   - **Haiku:** fully specified, mechanical, strong checks (rename, move files, fill a template, docs, one-file mock).
   - **Sonnet:** the default for specs and builds with tests (scripts, templates, workflows, a new check).
   - **Opus:** ambiguous, a contract or safety change, or a design the owner will defend (ADR, schema, guardrails).
   - Two or more "high" on ambiguity, blast radius or novelty: go up one tier. Strong checks and a copy of a pattern: go down one.
4. **Say it** in one line, and set the card: add `Models: spec X, build Y` to the issue and run `python scripts/board/set_models.py` to fill the board fields `Spec model` and `Build model`: `Spec: Sonnet. Build: Haiku. Why: ...`. Write the build model in the SPEC (`Recommended model:`).
5. **Run** every sub-agent with the card's field as that model (the `model` parameter: `Spec model` for the spec, `Build model` for the build). The owner can overrule.
6. **Double check while building.** Move up one tier and tell the owner when any of these happens:
   - the same test fails twice after a fix,
   - the agent changes a contract or a guardrail it was not asked to,
   - the result misses a criterion in the SPEC.
   A review by the next tier up is also fine for a risky merge.
7. **Report** at the end in one line: model used, whether it held, and what you would pick next time.

## Opus is capped, then hands over
An Opus agent (any Opus 5.x) designs the concept or solution in at most 3 loops, then stops and hands it to a smaller model (Sonnet or Haiku) to build. Put "at most 3 loops, then stop and report" in its prompt, ask for the plan as a written hand-over (decision, steps, tests), and tell the builder it came from Opus. Cheaper models may go further, but still move up a tier when stuck.

## Never
Pick Haiku for a safety rule, a contract or a first version of something new. Switch model silently.
