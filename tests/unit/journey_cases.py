"""Shared by the journey tests: every case as a finished report, and one made-up case with other words."""

from __future__ import annotations

from incident_agent.core.agent import Agent
from incident_agent.llm.scripted import SCRIPTS, ScriptedLLM
from incident_agent.report.schema import IncidentReport
from incident_agent.sim.scenarios import scenarios
from incident_agent.sim.world import World

SAMPLE_WORDS = ("fraud-detection", "postgres", "v2.3.1", "8841", "payment-service", "checkout-service", "deploy lock")


def report_of(name: str) -> IncidentReport:
    """Run one scripted case and return its report."""
    return Agent(World(scenarios()[name]), ScriptedLLM(SCRIPTS[name]), out=lambda s: None).run()


def all_reports() -> dict[str, IncidentReport]:
    """Every scripted case."""
    return {name: report_of(name) for name in SCRIPTS}


def made_up(paged: bool = True) -> IncidentReport:
    """A report with none of the sample's words, written by hand like a model and a harness would."""
    steps = [
        {
            "n": 1,
            "type": "reasoning",
            "category": "read",
            "tool": None,
            "text": "Look at the ledger queue.",
            "at": "09:05:00",
        },
        {
            "n": 1,
            "type": "action",
            "category": "read",
            "tool": "get_error_logs",
            "text": 'get_error_logs({"service": "ledger-api"})',
            "at": "09:05:01",
        },
        {
            "n": 1,
            "type": "observation",
            "category": "read",
            "tool": "get_error_logs",
            "text": "ERROR queue full",
            "at": "09:05:30",
        },
    ]
    return IncidentReport(
        incident_id="INC-X",
        status="ESCALATED" if paged else "RESOLVED",
        summary="Ledger queue filled after a config change.",
        root_cause={
            "description": "queue limit set to zero",
            "culprit_service": "ledger-api",
            "category": "config_change",
            "confidence": 0.8,
            "version": "r7",
            "deployed_at": "09:01",
        },
        evidence=[{"source": "get_error_logs", "finding": "queue full"}],
        timeline=[
            {"time": "09:01:00", "event": "ledger-api r7 deployed"},
            {"time": "09:04:00", "event": "alerts: ledger queue depth"},
        ],
        actions=[
            {
                "time": "09:06:00",
                "action": "restart_service",
                "args": {"service": "ledger-api"},
                "outcome": "success",
                "verified_healthy": not paged,
            }
        ],
        ruled_out=[],
        residual_risk=[],
        follow_ups=[{"item": "Raise the queue limit.", "owner": "ledger team", "priority": "P1"}],
        escalation={
            "paged": paged,
            "team": "ledger-oncall" if paged else None,
            "page_id": "PD-1" if paged else None,
            "reason": "x",
        },
        meta={"model": "m", "detected_at": "09:04:00"},
        steps=steps,
        metrics=[
            {
                "service": "ledger-api",
                "metric": "queue_depth_pct",
                "baseline": 5,
                "peak": 99,
                "slo": 50,
                "after": 10 if not paged else 90,
            }
        ],
        severity="High" if paged else "Low",
        do_now="Raise the queue limit now." if paged else "",
        why_human="Needs a config change the agent may not make." if paged else "",
        next_update="09:34" if paged else "",
        blocker="",
    )
