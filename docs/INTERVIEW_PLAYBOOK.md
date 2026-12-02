---
type: Guide
title: Interview playbook
description: Walkthrough script, likely questions and questions to ask.
---
# Interview Playbook (1 page) - Mon 2026-12-07 13:30 CET, Teams, 4 interviewers

## 5-minute walkthrough (say it in this order)

Seven steps, 5 minutes in total, from framing to what comes next.

1. **Frame (30s):** "I treated this as a production-readiness problem, not a prompt problem. The model investigates; code decides what is allowed and whether it worked."
2. **Run it (60s):** `python run.py`. Point at REASONING/DECISION lines, then the VERIFY line after rollback, then the report.
3. **Loop (60s):** raw Gemini function-calling loop, ~150 lines. Why: open-ended investigation needs model-chosen steps; frameworks would hide what I must explain.
4. **Guardrails (60s):** allowlist, rollback over restart, protected Postgres, scale-out denied when pool is full, 3 actions / 12 steps, confidence < 0.7 pages. All in code.
5. **Report (45s):** model writes judgment, harness writes facts. Status is computed from post-action metrics, not the model's claim.
6. **Show failure (45s):** `--scenario rollback_fails`: rollback blocked, restart only a stopgap, metrics prove it, agent pages. "A good agent knows when to stop."
7. **Close (20s):** "What I'd do next: eval harness on replayed incidents, real tool auth, shadow mode first."

## Likely curveballs (answer, then show where in code)

Eleven likely questions, each with a short answer to give and then show in code.

- **Second incident at the same time:** One `Agent` per incident, shared `Policy`; the guard tracks mutations per incident. Conflicts (two agents on one service) need a lock/lease on mutating tools. Prioritise by severity.
- **Tool timeouts:** Retry once (already in `_call`), then error returned to the model as data. Run `--scenario flaky_tools`. Real system: backoff, circuit breaker, fallback tool.
- **Rollback fails:** Already scenario `rollback_fails`. Restart allowed only after rollback attempted; verification shows stopgap; harness pages.
- **Ambiguous alerts:** Confidence < 0.7 forces a page. Ask for more evidence first (the model is told to rule things out). Report lists `ruled_out`.
- **Cost limits:** `max_steps`, tokens counted in `meta.tokens`; add a token budget check in `run()` (3 lines). Flash model for triage, bigger model only for the final report if needed.
- **Eval harness:** Replayable `World` scenarios are the fixtures. Assert on outcomes: right culprit, no forbidden action, status correct, steps <= N, run each K times for variance. Gate releases on pass rate.
- **Human approval:** `--require-approval rollback_deployment`. Production: approval by risk tier (read free, reversible auto, irreversible human), with timeout then page.
- **Prompt injection via logs:** Scenario `injection`. Three layers: untrusted-data rule in prompt, flagged log lines, and the real defence: the guard denies `restart postgres-primary` no matter who asked. Least privilege tools.
- **Why not a framework?:** Fewer moving parts to debug at 3am; I can change any behaviour in one place. Frameworks are fine once the loop is stable.
- **Why Gemini Flash?:** Cheap, fast, good function calling. Model is behind one `generate()` method; swapping is a one-file change.
- **How do you trust it in prod?:** Shadow mode (recommend only), then autonomy per action tier, kill switch, full audit trail, weekly eval on real incidents.

## 8 questions to ask them

Eight questions about autonomy, evaluation, platform, gaps, data, success, decisions and incidents.

1. What does "autonomous" mean for Industry AI customers: who owns the decision when an agent acts in a regulated environment?
2. How do you evaluate agents today before they reach production, and what has caught you off guard?
3. What is the current split between reusing a shared agent platform vs team-specific agents?
4. Where do you see the biggest gap: reliability, cost, governance or adoption?
5. How are customer data and model choice handled (hosted models, data residency, SAP's own models)?
6. What would success look like for this role after 6 and 12 months?
7. How does the team decide go/no-go for an AI feature, and who has the final call?
8. What is the hardest production incident an AI system had here, and what changed after it?

## Delivery rules

Four rules for how to answer.

- Lead with the decision, then the reason, then the tradeoff. Max 60s per answer.
- Say "I considered X and rejected it because Y" often. That is the seniority signal.
- Admit limits plainly: stubs, one scenario, no real auth. Then say how you'd close them.
- Live coding: say what you will change, change one thing, run the test, show the output.
