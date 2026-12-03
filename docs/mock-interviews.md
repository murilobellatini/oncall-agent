---
type: Plan
title: Mock interviews plan
description: How the two mock interviews run, 40 likely questions, the scoring checklist and where each answer lives in the deck.
---
# Mock interviews plan

Issue [#3](https://github.com/murilobellatini/oncall-agent/issues/3). Two mock rounds before the real interview, so answers come fast and calm. Claude plays the two interviewers, Murilo answers out loud. The brief asks about four things: architecture (A), assumptions (S), tradeoffs (T) and the report (R). Every question below carries one of those letters.

## The two roles

- **Delivery manager:** cares about delivery, support and process. Asks who decides, what breaks, who gets paged, how it ships.
- **Engineering manager:** a former architect, cares about architecture and industry AI. Asks why this design, what it costs, where it goes next.

## How a round runs

- **Who plays whom:** Claude is both interviewers, one per round. Murilo answers aloud, timed. Claude only asks, scores and gives one tip. It does not answer for him.
- **Round 1, quiz (30 min):** 10 questions per role, from the lists below. Lead with the decision, then the reason, then the cost. Max 60 seconds each.
- **Round 2, curveballs (30 min):** live changes in the [playbook](INTERVIEW_PLAYBOOK.md): a new tool, a new guardrail, a new scenario. Rule: say the change, change one thing, run the test, show the output. Use a scratch branch, never main.
- **Walkthrough (5 min):** the seven steps of the playbook on the [answer deck](deck.html), timed with a stopwatch. Must end inside 5:00.
- **After each round:** Claude scores with the checklist and lists the three weakest answers. Murilo repeats those once.

## Scoring checklist

Score each answer 0 or 1 per line. Target: 4 of 5 on 35 of 40 questions.

- [ ] Opens with the decision, not the history.
- [ ] Gives one reason and one cost ("I rejected X because Y").
- [ ] Under 60 seconds.
- [ ] Points to a slide, file or run as proof, with a real number.
- [ ] Admits a limit plainly and names the next step.

## Questions for the delivery manager

Slides: [recap](deck.html#recap), [safety](deck.html#safety), [proof](deck.html#proof). Runs: [clean](sample-runs/clean.txt), [rollback fails](sample-runs/rollback_fails.txt).

| # | Question | Brief | Answer lives in |
|---|---|---|---|
| 1 | Walk me through what happens at 03:14. | A | Slide 1 recap, clean run |
| 2 | When does the agent page a human? | A | Slide 3 safety, `policy.py` |
| 3 | Who decides the incident is fixed, the model or the code? | R | Slide 3, Slide 5, VERIFY line |
| 4 | What if the rollback fails? | S | Run rollback fails |
| 5 | What stops it making things worse? | T | Slide 3, `guardrails.py` |
| 6 | How do you test it without spending money? | T | Slide 6, `tests/scenarios/` |
| 7 | What does a run cost in steps and tokens? | A | Slide 6 tiles |
| 8 | What do I read first after an incident? | R | Slide 5, `clean.json` |
| 9 | How would we roll this out in production? | T | Playbook: shadow mode, tiers |
| 10 | How do we approve risky actions? | T | `--require-approval`, playbook |
| 11 | What if two incidents hit at once? | S | Slide 4 left out |
| 12 | What if a tool times out? | S | Run flaky tools |
| 13 | What if the alert is unclear? | S | Confidence below 0.7 pages |
| 14 | How do you audit what the agent did? | R | Timeline in the report |
| 15 | Who gets woken up, and with what summary? | A | `page_oncall`, report |
| 16 | How do you keep the runbooks current? | S | Slide 4, runbook tool |
| 17 | What happens when the model is down? | T | One `generate()` method, page |
| 18 | How do you measure it works over time? | T | Eval harness, playbook |
| 19 | What did you cut to ship on time? | T | Slide 4, `decisions.md` |
| 20 | What is your next step, in one sentence? | T | Playbook step 7 |

## Questions for the engineering manager

Slides: [architecture](deck.html#arch), [tradeoffs](deck.html#tradeoffs), [report](deck.html#report). Runs: [injection](sample-runs/injection.txt).

| # | Question | Brief | Answer lives in |
|---|---|---|---|
| 1 | Why one loop and no framework? | A | Slide 2, `decisions.md` |
| 2 | Why raw function calling? | A | `core/agent.py` |
| 3 | Why Gemini Flash, and how do you swap it? | T | `llm/` one method |
| 4 | Who starts a run, and how does it scale? | A | Slide 2 C4 view |
| 5 | Why do dependencies point down only? | A | `architecture.md` |
| 6 | What did you assume about the tools? | S | Slide 4 assumptions |
| 7 | What did you assume about the alerts? | S | Slide 4 assumptions |
| 8 | Which five choices cost you something? | T | Slide 4 diagram |
| 9 | Why do guardrails live in code? | T | Slide 3, `safety/` |
| 10 | How do you handle prompt injection from logs? | S | Run injection, three layers |
| 11 | Why does the harness write the record? | R | Slide 5 trust diagram |
| 12 | What is in the IncidentReport, and why? | R | `report/schema.py` |
| 13 | Why does it list what it ruled out? | R | `clean.json` |
| 14 | How would you evaluate agents before production? | T | Eval harness, scenarios as fixtures |
| 15 | How would learning from past reports work? | S | Slide 4 left out |
| 16 | How does this fit an industry AI customer? | A | `industry-ai-fit.md` |
| 17 | Who owns the decision in a regulated setting? | T | Approval tiers, audit trail |
| 18 | Where is customer data, and which model sees it? | S | `guardrails-and-security.md` |
| 19 | What is the weakest part of this design? | T | Stubs, one world, no real auth |
| 20 | What would you build in the next 90 days? | T | Playbook step 7 |

## Acceptance criteria

- [ ] Round 1 done twice (once per role), 20 questions each, scored.
- [ ] Round 2 done: one new tool, one new guardrail, one new scenario, each live with a green test.
- [ ] The 5-minute walkthrough ends inside 5:00 on the deck, twice in a row.
- [ ] 35 of 40 questions score 4 of 5; the three weakest answers were repeated once.
- [ ] Any gap found is a new issue, not a quiet fix.

## Check for the owner

- [ ] The 40 questions sound like what you expect.
- [ ] Two 30-minute rounds plus the walkthrough fit your week before Mon 2026-12-07.
- [ ] Curveballs stay on a scratch branch, nothing merges.

No PRD: rehearsal, no release.
