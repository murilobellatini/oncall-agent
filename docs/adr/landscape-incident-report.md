---
type: Documentation
title: Landscape for the incident report
---
# Landscape for the incident report

Companion to [ADR 0014](0014-incident-report-journey.md). Links only, no third-party screenshots are stored.

## Requirements (home assignment, [#76](https://github.com/murilobellatini/oncall-agent/issues/76))
- A1 final `IncidentReport` printed at the end. A2 likely root cause (service, version, category, confidence).
- A3 every action and its result. A4 escalate only when unresolved, with the reason.
- A5 reasoning and decision per step. A6 own schema, explained. A7 works for the example (fraud-detection-service v2.3.1, deploy 03:11, alerts 03:14).
- A8 simulated data labelled. A9 every run, no key for the offline demo.

## What others do
AI on-call agents:
- [AWS DevOps Agent](https://aws.amazon.com/blogs/devops/how-property-finder-automated-incident-management-with-aws-devops-agent/): investigation shown step by step, findings and mitigation plan in the ticket and chat.
- [incident.io AI SRE](https://incident.io/ai-sre): findings and a suggested fix inside the incident channel, with the evidence.
- [Datadog Bits AI SRE](https://www.datadoghq.com/blog/bits-ai-sre/): visible investigation steps, a short root cause with cited evidence.

Incident views:
- [Datadog incident details](https://docs.datadoghq.com/service_management/incident_management/incident_details/): severity and status on top, timeline, linked work.
- [PagerDuty incident](https://docs.pagerduty.com/incident-management/incidents/overview): status, urgency, responders, actions on the page.

Practice and standards:
- [Google SRE, managing incidents](https://sre.google/sre-book/managing-incidents/) and its example postmortem: roles, a live incident document, a short summary first.
- [PagerDuty severity levels](https://docs.pagerduty.com/ops-guides/incident-response-guide/severity-levels): a small fixed scale.
- Atlassian status words Investigating, Identified, Monitoring, Resolved: known second-hand, not opened here.
- [NIST SP 800-61 r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): the process only, no page layout.

Our choice: a four-word severity scale shown as a word, not a numbered level. Low is a visual issue; Medium is broken with a workaround; High is broken without a workaround; Critical is several things broken without a workaround, or data loss or mismatch. Escalation is High or Critical.

Our report shape is minimal: top card, What happened, What the agent did, Why a human is needed, Next steps, and the steps with reasoning collapsed. No extra sections.

No standard fixes the layout of a live incident page. None of the products above show a confidence percentage.

## Options
- Static HTML report only: cheapest, but no action surface and no trace outside the run.
- Chat card, HTML report and follow-up GitHub issue (chosen): matches the common pattern, every step is a link, one source of fields.
- Full web app: live updates and approvals, but weeks of work and a server for a take-home.
