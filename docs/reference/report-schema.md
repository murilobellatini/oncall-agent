---
type: Reference
title: Report schema
description: Why each field of the IncidentReport is there, who writes it, and which assignment item it answers.
---
# Report schema (version 3)

Our own schema for the final `IncidentReport` (assignment item A6). The model writes the judgment fields, the harness writes the facts. Each field is here because a reader of the page, the chat message, the issue or the email needs it in the first 10 seconds, or because a test needs to prove something.

| Field | Written by | Why it is there |
|---|---|---|
| `incident_id` | harness | one name for the run, in chat, report, issue and email |
| `status` | harness | RESOLVED only when the alert metrics are verifiably healthy and nobody was paged; the model never grades itself (A4) |
| `summary` | model | what happened, 280 characters at most (A2) |
| `root_cause` | model, harness adds `version` and `deployed_at` | service, version, category and confidence (A2, A7) |
| `evidence` | model | the findings behind the root cause, with the tool that found each |
| `timeline` | harness | the deploy, the alerts and the actions with their times (A7) |
| `actions` | harness | every action taken and its result (A3) |
| `ruled_out` | model | what was checked and dismissed, so nobody checks it twice |
| `residual_risk` | model | what stays risky after the run |
| `follow_ups` | model | the next steps with owner and priority, 100 characters each, 5 at most |
| `escalation` | harness | whether a human was paged, who, and why (A4) |
| `meta` | harness | model, steps, tokens, schema version, detection time; marks what is simulated (A8) |
| `steps` | harness | every reasoning, action, observation and guard decision, with the harness time `at` (A5) |
| `metrics` | harness | the alert metrics: baseline, peak, limit and the value after the last action |
| `severity` | model proposes, harness clamps | Low, Medium, High or Critical; escalated is at least High, resolved at most Medium (new in 3) |
| `do_now` | model, harness fills | the one thing to do now, 100 characters at most (new in 3) |
| `why_human` | model | why a human is needed, 200 characters at most, only when paged (new in 3) |
| `next_update` | harness | detection plus 30 minutes when paged, empty when resolved (new in 3) |
| `blocker` | harness | the tool and outcome of the last failed action, empty when none failed (new in 3) |

Old reports (schema 2) load with the new fields empty; the pages then leave out what they cannot show.
