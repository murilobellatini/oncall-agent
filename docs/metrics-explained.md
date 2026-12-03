---
type: Explainer
title: Reading the numbers
description: What each alert metric means, how this agent interprets it, and what counts as healthy.
---
![metrics](assets/banners/metrics.svg)

Four alerts fire at 03:14. Each one measures a different layer, and together they tell one story: a leak in one service slows everything that depends on it. This page explains each number in plain words and how the agent uses it.

## p99 latency: 480 ms to 2400 ms

![latency](assets/diagrams/latency.svg)

p99 is the time that 99 out of 100 requests beat. Put every payment in order from fastest to slowest; p99 is the time of the one at 99%. The slowest 1% take longer.

- **Why not the average?** The average hides the pain. Most payments can look fine while a few wait very long.
- **Real size:** `payment-service` handles about 1,200 requests per second (see `request_rate_rps` in `sim/data.py`). 1% is 12 payments every second now waiting over 2.4 seconds.
- **The jump:** 2400 / 480 = 5 times slower at the tail. Customers see spinners and timeouts.
- **Close cousins:** p50 is the typical request, p95 and p99 are the tail. SRE teams alert on the tail because that is where users give up.

## Error rate: 0.1% to 4.2%

Share of checkout requests that fail. 4.2% means about 4 of every 100 checkouts break, 42 times the normal rate. It rises because `checkout-service` gives up when `payment-service` is too slow (timeouts and exhausted retries).

## Connection pool exhausted

The database allows a fixed number of connections (200 in the logs). 100% used means a new request must wait for a free one. The leak keeps connections open ("187/200 held by fraud-detection-service"), so the pool never frees up and everything that needs the database queues.

## Memory pressure: 55% to 96%

Share of the memory limit in use. Near the limit the service spends time cleaning memory (GC overhead 38% in the logs) and risks being killed. It is the leak's own symptom: sessions opened and never released.

## What "healthy" means here

The harness checks four numbers against limits after every fix. All four must be under their limit.

| Metric | Normal | Incident | Healthy means |
|---|---|---|---|
| payment p99 latency | 480 ms | 2400 ms | under 600 ms |
| checkout error rate | 0.1% | 4.2% | under 0.5% |
| postgres pool used | 45% | 100% | under 70% |
| fraud memory used | 55% | 96% | under 70% |

Limits sit a little above normal, with headroom, and live in one place (`SLO` in `src/incident_agent/sim/data.py`). In a real company they come from each service's SLO (service level objective: the reliability target the team promised).

## How the agent reasons with them

The order matters: memory and pool problems start in `fraud-detection-service` at 03:11, latency and errors follow minutes later downstream. The agent looks for the earliest change, finds the deploy at 03:11, and rolls it back. Then the harness re-reads the four numbers: only when all are healthy is the incident marked RESOLVED.

Note: the numbers in this repo are simulated, shaped like real incidents. Real limits depend on the service.
