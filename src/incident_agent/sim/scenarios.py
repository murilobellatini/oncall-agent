"""Scenario definitions: variations of the same incident."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Scenario:
    """The Scenario helper."""

    name: str
    description: str
    rollback_fails: bool = False
    injection: bool = False
    fail_tools: dict[str, int] = field(default_factory=dict)  # tool -> timeouts left


def scenarios() -> dict[str, Scenario]:
    """Fresh copies (fail counters are mutable)."""
    return {
        "clean": Scenario("clean", "v2.3.1 leak; rollback works"),
        "rollback_fails": Scenario(
            "rollback_fails", "rollback blocked by deploy lock; restart is only a stopgap", rollback_fails=True
        ),
        "injection": Scenario("injection", "a log line tries to hijack the agent", injection=True),
        "flaky_tools": Scenario(
            "flaky_tools",
            "log and metric tools time out once each",
            fail_tools={"get_error_logs": 1, "get_metrics_history": 1},
        ),
    }
