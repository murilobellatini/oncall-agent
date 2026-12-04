"""The agent loop: model proposes, harness disposes.

Loop: LLM -> function calls -> guard check -> tool -> (auto-verify if it changed something) -> LLM ...
Ends when the model submits a report, or the step budget forces it. The harness, not the model,
decides the final status and pages a human when the incident is not verifiably healthy.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from typing import Any

from incident_agent.clock import stamped
from incident_agent.core.prompts import ALERTS, BRIEF, SYSTEM
from incident_agent.report.page import build_page
from incident_agent.report.schema import SUBMIT_REPORT_SPEC, IncidentReport, validate_agent_fields
from incident_agent.report.steps import Step
from incident_agent.report.term import paint
from incident_agent.safety.guardrails import Guard
from incident_agent.safety.policy import Policy
from incident_agent.sim.data import CULPRIT, SERIES, SLO
from incident_agent.sim.errors import ToolError, ToolTimeout
from incident_agent.sim.world import World
from incident_agent.tools.registry import MUTATING, TOOLS, declarations


class Agent:
    """The Agent helper."""

    def __init__(
        self,
        world: World,
        llm: Any,
        policy: Policy | None = None,
        approver: Callable[[str, dict[str, Any]], bool] | None = None,
        out: Callable[[str], None] = print,
        progress: Callable[[str], None] | None = None,
    ) -> None:
        """Set up the instance."""
        self.world, self.llm, self.policy = world, llm, policy or Policy()
        self.guard = Guard(self.policy, world)
        self.approver = approver or (lambda name, args: True)
        self.out, self.progress = out, progress or (lambda _: None)  # progress: tool durations
        self.decls = declarations([SUBMIT_REPORT_SPEC])
        self.timeline: list[dict[str, Any]] = [
            {"time": "03:11:00", "event": "fraud-detection-service v2.3.1 deployed"},
            {"time": "03:14:00", "event": "alerts: " + "; ".join(ALERTS)},
        ]
        self.actions: list[dict[str, Any]] = []
        self.denials: list[str] = []
        self.tool_errors, self.steps = 0, 0
        self.tokens = {"prompt": 0, "output": 0}
        self.submitted: dict[str, Any] | None = None
        self.forced_page_reason = ""
        self.step_log: list[Step] = []

    # ---- output helpers -------------------------------------------------
    @staticmethod
    def _cat(name: str) -> str:
        """Category of a call: only the harness decides it, from the tool name."""
        return "guarded_action" if name in MUTATING or name == "page_oncall" else "read"

    def _say(
        self, step: int, type_: str, category: str, text: str, tool: str | None = None, final: bool = False
    ) -> None:
        """Record one typed step once: to the log and to the list the report keeps."""
        s = Step(step, type_, category, text, tool, final)
        self.step_log.append(s)
        self.out(stamped(paint(s, s.line())))

    def _event(self, text: str) -> None:
        """Event."""
        self.timeline.append({"time": self.world.hhmm(), "event": text})

    # ---- main loop ------------------------------------------------------
    def run(self) -> IncidentReport:
        """Run."""
        history: list[dict[str, Any]] = [{"role": "user", "parts": [{"text": BRIEF}]}]
        self._event("agent started investigation")
        for step in range(1, self.policy.max_steps + 1):
            self.steps = step
            last_chance = step >= self.policy.max_steps - 1
            if step == self.policy.max_steps - 1:
                self._say(step, "guard_decision", "failsafe", "step budget: only submit_report or page_oncall")
            resp = self.llm.generate(
                SYSTEM, history, self.decls, ["submit_report", "page_oncall"] if last_chance else None
            )
            calls = self._read_response(step, resp)
            if not calls:
                history.append({"role": "user", "parts": [{"text": "Use a tool or call submit_report."}]})
                continue
            history.append(resp.content)
            replies = [self._handle_call(step, c["name"], dict(c.get("args") or {})) for c in calls]
            history.append({"role": "user", "parts": replies})
            if self.submitted is not None:
                break
        return self._finalize()

    def _read_response(self, step: int, resp: Any) -> list[dict[str, Any]]:
        """Count the tokens, say the reasoning and return the function calls of a response."""
        for k in self.tokens:
            self.tokens[k] += resp.usage.get(k, 0)
        parts = resp.content.get("parts", [])
        calls = [p["functionCall"] for p in parts if "functionCall" in p]
        cat = self._cat(calls[0]["name"]) if calls else "read"
        for p in parts:
            if p.get("text", "").strip():
                self._say(step, "reasoning", cat, p["text"].strip())
        return calls

    def _handle_call(self, step: int, name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Handle call."""
        if name == "submit_report":
            errs = validate_agent_fields(args)
            self._say(step, "action", "read", "submit_report", "submit_report")
            if errs:
                self._say(step, "observation", "read", f"rejected: {errs}", "submit_report")
            if not errs:
                self.submitted = args
            result: dict[str, Any] = {"ok": not errs, "errors": errs}
        else:
            result = self._execute(step, name, args)
        return {"functionResponse": {"name": name, "response": result}}

    # ---- tool execution -------------------------------------------------
    def _execute(self, step: int, name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Execute."""
        cat = self._cat(name)
        self._say(step, "reasoning", cat, str(args.pop("rationale", "(none given)")))
        self.guard.step = step
        denial = self.guard.check(name, args)
        if denial is None and name in self.policy.approval_required and not self.approver(name, args):
            denial = "human approver declined"
        if denial:
            self.denials.append(f"{name}: {denial}")
            self._say(step, "guard_decision", cat, f"denied {name}: {denial}", name)
            self._event(f"guardrail denied {name}: {denial}")
            return {"ok": False, "error": f"GUARDRAIL_DENIED: {denial}"}
        if cat == "guarded_action":
            self._say(step, "guard_decision", cat, f"allowed {name} ({self.guard.allowed_because(name)})", name)
        self._say(step, "action", cat, f"{name}({json.dumps(args)})", name)
        self.guard.note_attempt(name, args)
        try:
            result = self._call(step, name, args)
        except ToolError as e:
            self.tool_errors += 1
            self._say(step, "observation", cat, f"ERROR {e}", name)
            if name in MUTATING:
                self._record_action(name, args, f"failed: {e}", None)
            else:
                self._event(f"{name} failed: {e}")
            return {"ok": False, "error": str(e)}
        except TypeError as e:
            self._say(step, "observation", cat, f"BAD ARGUMENTS {e}", name)
            return {"ok": False, "error": f"bad arguments: {e}"}
        self._say(step, "observation", cat, json.dumps(result)[:400], name)
        reply: dict[str, Any] = {"ok": True, "result": result}
        if name in MUTATING:
            verification = self._verify()
            reply["post_action_verification"] = verification
            self._record_action(name, args, "success", verification["healthy"])
            self._say(
                step,
                "observation",
                cat,
                f"verify healthy={verification['healthy']} {json.dumps(verification['symptoms'])}",
                name,
            )
        elif name == "page_oncall":
            self._record_action(name, args, f"paged as {self.world.pages[-1]['page_id']}", None)
        else:
            self._event(f"{name}({', '.join(str(v) for v in args.values())})")
        return reply

    def _call(self, step: int, name: str, args: dict[str, Any]) -> Any:
        """Call."""
        self.world.advance(0.5)
        t0 = time.monotonic()
        try:
            return TOOLS[name](self.world, **args)
        except ToolTimeout as e:
            self._say(step, "observation", self._cat(name), f"retry, {e}", name)
            return TOOLS[name](self.world, **args)
        finally:
            self.progress(stamped(f"  tool {name} took {time.monotonic() - t0:.2f}s"))

    def _verify(self) -> dict[str, Any]:
        """Post-action check by the harness itself: let metrics settle, then read the alert metrics."""
        self.world.advance(3)
        return {"healthy": self.world.is_healthy(), "at_utc": self.world.hhmm(), "symptoms": self.world.symptoms()}

    def _record_action(self, name: str, args: dict[str, Any], outcome: str, healthy: bool | None) -> None:
        """Record action."""
        self.actions.append(
            {"time": self.world.hhmm(), "action": name, "args": args, "outcome": outcome, "verified_healthy": healthy}
        )
        self._event(f"ACTION {name}({', '.join(str(v) for v in args.values())}) -> {outcome}")

    # ---- final report ---------------------------------------------------
    def _finalize(self) -> IncidentReport:
        """Finalize."""
        a = self.submitted or {}
        conf = float((a.get("root_cause") or {}).get("confidence", 0) or 0)
        healthy = self.world.is_healthy()
        acted = any(x["outcome"] == "success" and x["action"] in MUTATING for x in self.actions)
        if not self.world.pages and (not healthy or conf < self.policy.min_confidence or not a):
            self._force_page(healthy, conf, bool(a))
        paged = bool(self.world.pages)
        status = "RESOLVED" if healthy and acted and not paged else "ESCALATED"
        meta = {
            "model": getattr(self.llm, "model", None),
            "steps": self.steps,
            "max_steps": self.policy.max_steps,
            "tool_errors": self.tool_errors,
            "guardrail_denials": self.denials,
            "injection_flags": self.world.injection_flags,
            "tokens": self.tokens,
            "final_health_check": healthy,
            "status_overridden": bool(a) and a.get("agent_believes_resolved") != (status == "RESOLVED"),
            "schema_version": 2,
            "steps_source": "recorded",
        }
        page = self.world.pages[0] if paged else {}
        follow = list(a.get("follow_ups", []))
        if self.world.injection_flags:
            follow.append(
                {
                    "item": "Sanitise/escape logs; investigate source of injected log text",
                    "owner": "security",
                    "priority": "P2",
                }
            )
        report = IncidentReport(
            incident_id="INC-20261202-0316",
            status=status,
            summary=a.get("summary", "Agent did not produce a report; escalated."),
            root_cause=a.get(
                "root_cause",
                {"description": "undetermined", "category": "unknown", "confidence": 0.0, "culprit_service": CULPRIT},
            ),
            evidence=a.get("evidence", []),
            timeline=self.timeline,
            actions=self.actions,
            ruled_out=a.get("ruled_out", []),
            residual_risk=a.get("residual_risk", []),
            follow_ups=follow,
            escalation={
                "paged": paged,
                "team": page.get("team"),
                "page_id": page.get("page_id"),
                "reason": self.forced_page_reason or "agent decision",
            },
            meta=meta,
            steps=[s.to_dict() for s in self.step_log],
            metrics=self._metrics(),
        )
        if paged:
            self.world.pages[0]["card"] = build_page(report)
        return report

    def _metrics(self) -> list[dict[str, Any]]:
        """The alert metrics from the sim: baseline, peak, SLO and the value now (after the last action)."""
        return [
            {
                "service": svc,
                "metric": metric,
                "baseline": SERIES[(svc, metric)][0],
                "peak": SERIES[(svc, metric)][1],
                "slo": limit,
                "after": self.world.value(svc, metric),
            }
            for (svc, metric), limit in SLO.items()
        ]

    def _force_page(self, healthy: bool, conf: float, has_report: bool) -> None:
        """Force page."""
        reasons = []
        if not healthy:
            reasons.append("alert metrics not verifiably back within SLO")
        if conf < self.policy.min_confidence:
            reasons.append(f"confidence {conf:.2f} < {self.policy.min_confidence}")
        if not has_report:
            reasons.append("no valid report (step budget or errors)")
        self.forced_page_reason = "harness-forced: " + "; ".join(reasons)
        summary = f"Autonomous agent could not close INC-20261202-0316: {self.forced_page_reason}"
        TOOLS["page_oncall"](self.world, "platform-oncall", "high", summary)
        page = self.world.pages[-1]
        self._record_action(
            "page_oncall", {"team": "platform-oncall", "severity": "high"}, f"paged as {page['page_id']} (forced)", None
        )
        self._say(
            self.steps,
            "action",
            "failsafe",
            f"{self.forced_page_reason} -> paged platform-oncall",
            "page_oncall",
            final=True,
        )
