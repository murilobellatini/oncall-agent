Clickable MOCK of the incident-agent user journey (issue #76). Open index.html.
Sample: rollback_fails (INC-20261202-0316): NOT FIXED, ESCALATED. Static files, no network; small inline JS only.

Steps: index.html (1 channel, Slack/Teams toggle) -> report.html (2) -> issue.html (3) -> notify.html (4).

MOCKED (not real in this demo):
- The Slack and Teams messages, channel, sidebar, Replay animation.
- The follow-up GitHub issue page (no issue is created; in the real product the agent creates it for traceability).
- The page (PD-4100) and the email (nothing is sent).
- The panels behind report links (sim:// pages); pipeline run #8841 status and lock time (inferred); impact line, SEV-2 label, status word, last/next update times, detection source.
- Per-step durations come from timeline gaps; the restart duration is not in the data.
- Pending next steps on the timeline; the deck slide thumbnail.

REAL (from the sample run rollback_fails.json and palette.py):
- Root cause, confidence 0.9, evidence and tool names, actions and outcomes, timeline times, metrics, ruled out, follow-ups, escalation reason, meta (steps 11 of 12, tokens, model).
- Colours from src/incident_agent/report/palette.py.

Assignment A1-A9 are mapped in report.html (details: Why this report holds what it holds).
