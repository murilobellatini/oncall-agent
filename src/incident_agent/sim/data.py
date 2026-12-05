"""Static story data: topology, metric shapes, SLOs, deployments and log lines.

Story: fraud-detection-service v2.3.1 (03:11 UTC) leaks DB sessions -> postgres-primary
pool exhausted -> payment-service slow -> checkout-service errors. Rolling back fixes it.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from incident_agent.words import Level

T0 = datetime(2026, 12, 2, 3, 0, tzinfo=UTC)  # minute 0 == 03:00 UTC
DEPLOY_MIN = 11  # fraud-detection-service v2.3.1
DETECTION_MIN = 14  # the alerts fire
START_MIN = 16  # agent starts, 2 minutes after the alerts
CULPRIT = "fraud-detection-service"


@dataclass(frozen=True)
class Deployment:
    """One release of a service; `deployed_min` is minutes after 03:00 UTC, negative when before."""

    service: str
    version: str
    previous_version: str
    deployed_min: int
    author: str
    change: str


@dataclass(frozen=True)
class LogLine:
    """One log line of a service at a minute after 03:00 UTC."""

    minute: float
    service: str
    level: Level
    message: str


DEPENDS_ON: dict[str, list[str]] = {
    "checkout-service": ["payment-service"],
    "payment-service": ["fraud-detection-service", "postgres-primary"],
    "fraud-detection-service": ["postgres-primary"],
    "postgres-primary": [],
    "notifications-service": [],
}

# (service, metric) -> (baseline, peak during the incident)
SERIES: dict[tuple[str, str], tuple[float, float]] = {
    ("payment-service", "p99_latency_ms"): (480, 2400),
    ("checkout-service", "error_rate_pct"): (0.1, 4.2),
    ("postgres-primary", "connection_pool_used_pct"): (45, 100),
    ("fraud-detection-service", "memory_used_pct"): (55, 96),
    ("payment-service", "request_rate_rps"): (1200, 1210),
    ("payment-service", "cpu_pct"): (38, 41),
    ("postgres-primary", "cpu_pct"): (41, 58),
    ("notifications-service", "error_rate_pct"): (0.2, 0.2),
}

# Alert metrics must be back under these values to call the incident healthy.
SLO: dict[tuple[str, str], float] = {
    ("payment-service", "p99_latency_ms"): 600,
    ("checkout-service", "error_rate_pct"): 0.5,
    ("postgres-primary", "connection_pool_used_pct"): 70,
    ("fraud-detection-service", "memory_used_pct"): 70,
}

DEPLOYMENTS: tuple[Deployment, ...] = (
    Deployment(
        "fraud-detection-service",
        "v2.3.1",
        "v2.3.0",
        DEPLOY_MIN,
        "ci/release-bot",
        "feature-store batching + async scoring path",
    ),
    Deployment("notifications-service", "v1.9.0", "v1.8.4", -20, "ci/release-bot", "email template refresh"),
    Deployment("payment-service", "v5.8.2", "v5.8.1", -600, "ci/release-bot", "currency rounding fix"),
)

WARN, ERROR, FATAL = Level.WARN, Level.ERROR, Level.FATAL
FRAUD, PG, PAY, CHK, NOTIF = (
    "fraud-detection-service",
    "postgres-primary",
    "payment-service",
    "checkout-service",
    "notifications-service",
)
LOGS: tuple[LogLine, ...] = (
    LogLine(12.0, FRAUD, WARN, "feature_store: db session opened and never released active_sessions=212"),
    LogLine(13.0, FRAUD, WARN, "memory 78% of limit, heap growing 2.1MB/s"),
    LogLine(14.0, FRAUD, ERROR, "QueuePool limit of size 20 reached, connection timed out after 30s"),
    LogLine(14.5, FRAUD, WARN, "GC overhead 38% of cpu time"),
    LogLine(15.0, FRAUD, ERROR, "scoring latency p99=1900ms (SLO 150ms)"),
    LogLine(13.5, PG, WARN, "remaining connection slots are reserved for superuser"),
    LogLine(14.0, PG, FATAL, "sorry, too many clients already"),
    LogLine(14.2, PG, WARN, "app=fraud-detection-service holds 187/200 connections (idle in transaction)"),
    LogLine(14.0, PAY, ERROR, "timeout awaiting fraud-score after 2000ms"),
    LogLine(14.5, PAY, ERROR, "OperationalError: connection pool exhausted"),
    LogLine(14.0, CHK, ERROR, "upstream payment-service 504 Gateway Timeout"),
    LogLine(14.5, CHK, WARN, "retry budget exhausted for POST /pay"),
    LogLine(5.0, NOTIF, WARN, "template cache miss for locale=pt-BR (benign)"),
)
