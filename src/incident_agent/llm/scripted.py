"""Scripted stand-in for the LLM: tests and the offline backup demo only (never the default)."""

from __future__ import annotations

from typing import Any

from incident_agent.llm.gemini import LLMResponse
from incident_agent.sim.scenarios import Scenario, default_scenarios


def call(name: str, why: str = "scripted step", **args: Any) -> dict[str, Any]:
    """Call."""
    return {"name": name, "args": {**args, "rationale": why}}


def report(
    confidence: float = 0.93,
    believes_resolved: bool = True,
    severity: str = "Low",
    do_now: str = "",
    why_human: str = "",
    follow_ups: list[dict[str, str]] | None = None,
    culprit: str = "fraud-detection-service",
    version: str = "v2.3.1",
) -> dict[str, Any]:
    """The scripted submit_report call; severity, do-now and why-human are what the model would propose."""
    story = (culprit, version) == ("fraud-detection-service", "v2.3.1")
    cause = (
        "v2.3.1 feature-store change never releases DB sessions" if story else f"{version} exhausts a shared resource"
    )
    seen = (
        "v2.3.1 deployed 03:11, 3 min before alerts" if story else f"{version} of {culprit} deployed before the alerts"
    )
    held = "postgres: fraud-detection holds 187/200 connections" if story else f"postgres: {culprit} holds the pool"
    summary = (
        "fraud-detection-service v2.3.1 leaked DB sessions and exhausted the postgres pool."
        if story
        else f"{culprit} {version} exhausted the shared resources."
    )
    ruled = [{"hypothesis": "traffic spike", "why": "payment request_rate flat at ~1200 rps"}]
    if story:
        ruled.append({"hypothesis": "payment-service v5.8.2", "why": "deployed 10h earlier, no change in metrics then"})
    return {
        "name": "submit_report",
        "args": {
            "summary": summary,
            "agent_believes_resolved": believes_resolved,
            "severity": severity,
            "do_now": do_now,
            "why_human": why_human,
            "root_cause": {
                "description": cause,
                "culprit_service": culprit,
                "category": "bad_deploy",
                "confidence": confidence,
            },
            "evidence": [
                {"source": "get_recent_deployments", "finding": seen},
                {"source": "get_error_logs", "finding": held},
            ],
            "ruled_out": ruled,
            "residual_risk": [f"{version} must not be redeployed until the leak is fixed"],
            "follow_ups": follow_ups
            or [{"item": "Fix session leak, add pool-usage canary gate", "owner": "fraud-team", "priority": "P1"}],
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
            follow_ups=[
                {"item": "Cancel the run, then roll back.", "owner": "platform-oncall", "priority": "P1"},
                {"item": "Fix the session leak.", "owner": "platform team", "priority": "P2"},
                {"item": "Fix the lock that blocked the rollback.", "owner": "devops team", "priority": "P2"},
            ],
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


def generic_script(sc: Scenario) -> list[dict[str, Any]]:
    """The offline script of any scenario file: investigate, fix the culprit by rollback, or escalate when blocked."""
    investigate = [
        INVESTIGATE[0],
        INVESTIGATE[1],
        INVESTIGATE[2],
        INVESTIGATE[3],
        call("get_error_logs", "Confirm the leak signature", service=sc.deploy_service, since_minutes=15),
        INVESTIGATE[5],
    ]
    rollback = call(
        "rollback_deployment", "Roll back the correlated deploy", service=sc.deploy_service, version=sc.deploy_previous
    )
    if not sc.rollback_fails:
        return [
            *investigate,
            rollback,
            report(severity="Medium", culprit=sc.deploy_service, version=sc.deploy_version),
        ]
    page = call(
        "page_oncall",
        "Stopgap is not a fix; need a human",
        team="platform-oncall",
        severity="high",
        summary="Rollback blocked by the deploy lock; restart only a stopgap.",
    )
    follow = [{"item": "Roll back once the lock is cleared.", "owner": "platform-oncall", "priority": "P1"}]
    stop = call("restart_service", "Rollback blocked; restart as stopgap", service=sc.deploy_service)
    last = report(
        0.9,
        False,
        "Critical",
        "Clear the deploy lock, then roll back.",
        "The agent cannot clear the lock.",
        follow,
        sc.deploy_service,
        sc.deploy_version,
    )
    return [*investigate, rollback, rollback, stop, page, last]


def script_for(name: str, rollback_fails: bool = False, scenario: Scenario | None = None) -> list[dict[str, Any]]:
    """The script of a scenario: its own for a default one, the generic one for a file that differs from the default."""
    if scenario is not None and default_scenarios().get(name) != scenario:
        return generic_script(scenario)
    return SCRIPTS.get(name) or SCRIPTS["rollback_fails" if rollback_fails else "clean"]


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
