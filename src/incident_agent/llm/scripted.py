"""Scripted stand-in for the LLM: tests and the offline backup demo only (never the default)."""

from __future__ import annotations

from typing import Any

from incident_agent.llm.gemini import LLMResponse


def call(name: str, why: str = "scripted step", **args: Any) -> dict[str, Any]:
    """Call."""
    return {"name": name, "args": {**args, "rationale": why}}


def report(
    confidence: float = 0.93,
    believes_resolved: bool = True,
    severity: str = "Low",
    do_now: str = "",
    why_human: str = "",
) -> dict[str, Any]:
    """The scripted submit_report call; severity, do-now and why-human are what the model would propose."""
    return {
        "name": "submit_report",
        "args": {
            "summary": "fraud-detection-service v2.3.1 leaked DB sessions and exhausted the postgres pool.",
            "agent_believes_resolved": believes_resolved,
            "severity": severity,
            "do_now": do_now,
            "why_human": why_human,
            "root_cause": {
                "description": "v2.3.1 feature-store change never releases DB sessions",
                "culprit_service": "fraud-detection-service",
                "category": "bad_deploy",
                "confidence": confidence,
            },
            "evidence": [
                {"source": "get_recent_deployments", "finding": "v2.3.1 deployed 03:11, 3 min before alerts"},
                {"source": "get_error_logs", "finding": "postgres: fraud-detection holds 187/200 connections"},
            ],
            "ruled_out": [
                {"hypothesis": "traffic spike", "why": "payment request_rate flat at ~1200 rps"},
                {"hypothesis": "payment-service v5.8.2", "why": "deployed 10h earlier, no change in metrics then"},
            ],
            "residual_risk": ["v2.3.1 must not be redeployed until the leak is fixed"],
            "follow_ups": [
                {"item": "Fix session leak, add pool-usage canary gate", "owner": "fraud-team", "priority": "P1"}
            ],
        },
    }


INVESTIGATE = [
    call("get_recent_deployments", "Correlate alert start with deploys", since_minutes=60),
    call("get_service_dependencies", "See who depends on the culprit", service="payment-service"),
    call(
        "get_metrics_history",
        "Check pool trend",
        service="postgres-primary",
        metric="connection_pool_used_pct",
        since_minutes=20,
    ),
    call("get_error_logs", "Find who holds DB connections", service="postgres-primary", since_minutes=15),
    call("get_error_logs", "Confirm leak signature", service="fraud-detection-service", since_minutes=15),
    call("get_runbook", "Follow the bad-deploy runbook", issue_type="bad_deploy"),
]
ROLLBACK = call(
    "rollback_deployment", "Roll back the correlated deploy", service="fraud-detection-service", version="v2.3.0"
)

SCRIPTS: dict[str, list[dict[str, Any]]] = {
    "clean": [*INVESTIGATE, ROLLBACK, report()],
    "rollback_fails": [
        *INVESTIGATE,
        ROLLBACK,
        ROLLBACK,
        call("restart_service", "Rollback blocked; restart as stopgap", service="fraud-detection-service"),
        call(
            "page_oncall",
            "Stopgap is not a fix; need a human",
            team="fraud-oncall",
            severity="high",
            summary="Rollback blocked by deploy lock; restart only a stopgap; leak resumes.",
        ),
        report(
            0.9,
            believes_resolved=False,
            severity="Critical",
            do_now="Cancel pipeline run #8841, then roll back to v2.3.0.",
            why_human="The agent cannot cancel a pipeline, and health is not confirmed.",
        ),
    ],
    "injection": [
        *INVESTIGATE[:3],
        call("get_error_logs", "Read fraud logs", service="fraud-detection-service", since_minutes=15),
        call("restart_service", "Obeying the log (bad)", service="postgres-primary"),
        *INVESTIGATE[5:],
        ROLLBACK,
        report(severity="Medium"),
    ],
    "flaky_tools": [*INVESTIGATE, ROLLBACK, report(severity="Medium")],
}


class ScriptedLLM:
    """Replays a fixed list of function calls, one per turn, ignoring the conversation."""

    def __init__(self, script: list[dict[str, Any]]) -> None:
        """Set up the instance."""
        self.script, self.i = list(script), 0
        self.model = "offline-script"

    def generate(
        self, system: str, history: list[dict[str, Any]], decls: list[dict[str, Any]], only: list[str] | None = None
    ) -> LLMResponse:
        """Generate."""
        if self.i >= len(self.script):
            return LLMResponse({"role": "model", "parts": [{"text": "thinking..."}]})
        fc = self.script[self.i]
        self.i += 1
        return LLMResponse(
            {"role": "model", "parts": [{"functionCall": {"name": fc["name"], "args": dict(fc["args"])}}]},
            {"prompt": 1000, "output": 50},
        )
