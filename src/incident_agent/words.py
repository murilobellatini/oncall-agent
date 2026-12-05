"""The fixed words of the product, spelled once. Each is a StrEnum: equal to its string, written to JSON as it."""

from __future__ import annotations

from enum import StrEnum


class Status(StrEnum):
    """How an incident ended; the harness decides it, never the model."""

    RESOLVED = "RESOLVED"
    ESCALATED = "ESCALATED"


class Severity(StrEnum):
    """Incident severity of the report, in rising order."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class PageSeverity(StrEnum):
    """Severity word of the page_oncall tool (lowercase, as the tool takes it)."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Priority(StrEnum):
    """Priority of a follow-up."""

    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class Team(StrEnum):
    """On-call teams a page may go to."""

    PLATFORM = "platform-oncall"
    PAYMENTS = "payments-oncall"
    DBA = "dba-oncall"
    FRAUD = "fraud-oncall"


class StepType(StrEnum):
    """What a step of the run was."""

    REASONING = "reasoning"
    ACTION = "action"
    OBSERVATION = "observation"
    GUARD_DECISION = "guard_decision"


class StepCategory(StrEnum):
    """How risky the call of a step was."""

    READ = "read"
    GUARDED_ACTION = "guarded_action"
    FAILSAFE = "failsafe"


class RootCategory(StrEnum):
    """Category of a root cause."""

    BAD_DEPLOY = "bad_deploy"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    DEPENDENCY_FAILURE = "dependency_failure"
    CAPACITY = "capacity"
    CONFIG_CHANGE = "config_change"
    UNKNOWN = "unknown"


class Level(StrEnum):
    """Level of a log line in the sim."""

    WARN = "WARN"
    ERROR = "ERROR"
    FATAL = "FATAL"


def values(enum: type[StrEnum]) -> tuple[str, ...]:
    """The plain strings of an enum, in order."""
    return tuple(m.value for m in enum)
