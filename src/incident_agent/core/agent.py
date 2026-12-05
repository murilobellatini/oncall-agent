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
from incident_agent.core.fields import hhmm, metrics, root_cause, schema3
from incident_agent.core.prompts import ALERTS, SYSTEM, brief
from incident_agent.report import limits
from incident_agent.report.parts import Action, Event, FollowUp
from incident_agent.report.schema import SUBMIT_REPORT_SPEC, IncidentReport, validate_agent_fields
from incident_agent.report.steps import Step
from incident_agent.report.term import paint
from incident_agent.safety.guardrails import Guard
from incident_agent.safety.policy import Policy
from incident_agent.sim.data import DETECTION_MIN
from incident_agent.sim.errors import ToolError, ToolTimeout
from incident_agent.sim.world import World
from incident_agent.tools.registry import MUTATING, TOOLS, declarations
from incident_agent.words import PageSeverity, Priority, Status, StepCategory, StepType, Team


class Agent:
    """The agent loop: asks the model, guards and runs each tool call, and builds the report."""

    def __init__(
        self,
        world: World,
        llm: Any,
        policy: Policy | None = None,
        approver: Callable[[str, dict[str, Any]], bool] | None = None,
        out: Callable[[str], None] = print,
        progress: Callable[[str], None] | None = None,
    ) -> None:
        """Set up the loop: the guard, the starting timeline and empty records of actions, denials and steps."""
        self.world, self.llm, self.policy = world, llm, policy or Policy()
        self.guard = Guard(self.policy, world)
        self.approver = approver or (lambda name, args: True)
        self.out, self.progress = out, progress or (lambda _: None)  # progress: tool durations
        self.decls = declarations([SUBMIT_REPORT_SPEC])
        self.timeline: list[Event] = [
            Event(f"03:{world.deploy_min:02d}:00", f"{world.culprit} {world.scenario.deploy_version} deployed"),
            Event("03:14:00", "alerts: " + "; ".join(ALERTS)),
        ]
        self.actions: list[Action] = []
        self.denials: list[str] = []
        self.tool_errors, self.steps = 0, 0
        self.tokens = {"prompt": 0, "output": 0}
        self.submitted: dict[str, Any] | None = None
        self.forced_page_reason = ""
        self.step_log: list[Step] = []

    # ---- output helpers -------------------------------------------------
    @staticmethod
    def _cat(name: str) -> StepCategory:
        """Category of a call: only the harness decides it, from the tool name."""
        return StepCategory.GUARDED_ACTION if name in MUTATING or name == "page_oncall" else StepCategory.READ

    def _say(
        self,
        step: int,
        type_: StepType,
        category: StepCategory,
        text: str,
        tool: str | None = None,
        final: bool = False,
    ) -> None:
        """Record one typed step once: to the log and to the list the report keeps."""
        s = Step(step, type_, category, text, tool, final, at=self.world.stamp())
        self.step_log.append(s)
        self.out(stamped(paint(s, s.line())))

    def _event(self, text: str) -> None:
        """Add a line to the timeline at the simulated time."""
        self.timeline.append(Event(self.world.hhmm(), text))

    # ---- main loop ------------------------------------------------------
    def run(self) -> IncidentReport:
        """Ask the model step by step, run what it calls, and return the report when it submits or the budget ends."""
        history: list[dict[str, Any]] = [{"role": "user", "parts": [{"text": brief(self.world)}]}]
        self._event("agent started investigation")
        for step in range(1, self.policy.max_steps + 1):
            self.steps = step
            last_chance = step >= self.policy.max_steps - 1
            if step == self.policy.max_steps - 1:
                self._say(
                    step,
                    StepType.GUARD_DECISION,
                    StepCategory.FAILSAFE,
                    "step budget: only submit_report or page_oncall",
                )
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
        cat = self._cat(calls[0]["name"]) if calls else StepCategory.READ
        for p in parts:
            if p.get("text", "").strip():
                self._say(step, StepType.REASONING, cat, p["text"].strip())
        return calls

    def _handle_call(self, step: int, name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Handle one function call of the model: a report submission or a tool."""
        read = StepCategory.READ
        if name == "submit_report":
            errs = validate_agent_fields(args)
            if not any(s.n == step and s.type == StepType.REASONING for s in self.step_log):
                self._say(step, StepType.REASONING, read, "(none given)")
            self._say(step, StepType.ACTION, read, "submit_report", "submit_report")
            if errs:
                self._say(step, StepType.OBSERVATION, read, f"rejected: {errs}", "submit_report")
            if not errs:
                self.submitted = args
            result: dict[str, Any] = {"ok": not errs, "errors": errs}
        else:
            result = self._execute(step, name, args)
        return {"functionResponse": {"name": name, "response": result}}

    # ---- tool execution -------------------------------------------------
    def _execute(self, step: int, name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Guard, approve, run and verify one tool call; return the reply the model reads."""
        cat = self._cat(name)
        self._say(step, StepType.REASONING, cat, str(args.pop("rationale", "(none given)")))
        self.guard.step = step
        denial = self.guard.check(name, args)
        if denial is None and name in self.policy.approval_required and not self.approver(name, args):
            denial = "human approver declined"
        if denial:
            self.denials.append(f"{name}: {denial}")
            self._say(step, StepType.GUARD_DECISION, cat, f"denied {name}: {denial}", name)
            self._event(f"guardrail denied {name}: {denial}")
            return {"ok": False, "error": f"GUARDRAIL_DENIED: {denial}"}
        if cat == StepCategory.GUARDED_ACTION:
            reason = self.guard.allowed_because(name)
            self._say(step, StepType.GUARD_DECISION, cat, f"allowed {name} ({reason})", name)
        self._say(step, StepType.ACTION, cat, f"{name}({json.dumps(args)})", name)
        self.guard.note_attempt(name, args)
        try:
            result = self._call(step, name, args)
        except ToolError as e:
            self.tool_errors += 1
            self._say(step, StepType.OBSERVATION, cat, f"ERROR {e}", name)
            if name in MUTATING:
                self._record_action(name, args, f"failed: {e}", None)
            else:
                self._event(f"{name} failed: {e}")
            return {"ok": False, "error": str(e)}
        except TypeError as e:
            self._say(step, StepType.OBSERVATION, cat, f"BAD ARGUMENTS {e}", name)
            return {"ok": False, "error": f"bad arguments: {e}"}
        self._say(step, StepType.OBSERVATION, cat, json.dumps(result)[:400], name)
        reply: dict[str, Any] = {"ok": True, "result": result}
        if name in MUTATING:
            verification = self._verify()
            reply["post_action_verification"] = verification
            self._record_action(name, args, "success", verification["healthy"])
            self._say(
                step,
                StepType.OBSERVATION,
                cat,
                f"verify healthy={verification['healthy']} {json.dumps(verification['symptoms'])}",
                name,
            )
        elif name == "page_oncall":
            self._record_action(name, args, f"paged as {self.world.pages[-1].page_id}", None)
        else:
            self._event(f"{name}({', '.join(str(v) for v in args.values())})")
        return reply

    def _call(self, step: int, name: str, args: dict[str, Any]) -> Any:
        """Run the tool once, and once more after a timeout."""
        self.world.advance(0.5)
        t0 = time.monotonic()
        try:
            return TOOLS[name](self.world, **args)
        except ToolTimeout as e:
            self._say(step, StepType.OBSERVATION, self._cat(name), f"retry, {e}", name)
            return TOOLS[name](self.world, **args)
        finally:
            self.progress(stamped(f"  tool {name} took {time.monotonic() - t0:.2f}s"))

    def _verify(self) -> dict[str, Any]:
        """Post-action check by the harness itself: let metrics settle, then read the alert metrics."""
        self.world.advance(3)
        return {"healthy": self.world.is_healthy(), "at_utc": self.world.hhmm(), "symptoms": self.world.symptoms()}

    def _record_action(self, name: str, args: dict[str, Any], outcome: str, healthy: bool | None) -> None:
        """Keep the action for the report and add it to the timeline."""
        self.actions.append(Action(self.world.hhmm(), name, args, outcome, healthy))
        self._event(f"ACTION {name}({', '.join(str(v) for v in args.values())}) -> {outcome}")

    # ---- final report ---------------------------------------------------
    def _finalize(self) -> IncidentReport:
        """Build the report: the model's judgment fields plus the facts and the final status written by the harness."""
        a = self.submitted or {}
        conf = float((a.get("root_cause") or {}).get("confidence", 0) or 0)
        healthy = self.world.is_healthy()
        acted = any(x.outcome == "success" and x.action in MUTATING for x in self.actions)
        if not self.world.pages and (not healthy or conf < self.policy.min_confidence or not a):
            self._force_page(healthy, conf, bool(a))
        paged = bool(self.world.pages)
        status = Status.RESOLVED if healthy and acted and not paged else Status.ESCALATED
        meta = {
            "model": getattr(self.llm, "model", None),
            "steps": self.steps,
            "max_steps": self.policy.max_steps,
            "tool_errors": self.tool_errors,
            "guardrail_denials": self.denials,
            "injection_flags": self.world.injection_flags,
            "tokens": self.tokens,
            "final_health_check": healthy,
            "status_overridden": bool(a) and a.get("agent_believes_resolved") != (status == Status.RESOLVED),
            "schema_version": 3,
            "steps_source": "recorded",
            "detected_at": hhmm(DETECTION_MIN),
        }
        page = self.world.pages[0] if paged else None
        follow = list(a.get("follow_ups", []))[: limits.NEXT_STEPS_MAX - bool(self.world.injection_flags)]
        if self.world.injection_flags:
            follow.append(
                FollowUp(
                    "Sanitise/escape logs; investigate source of injected log text", "security", Priority.P2
                ).to_dict()
            )
        report = IncidentReport(
            incident_id="INC-20261202-0316",
            status=status.value,
            summary=a.get("summary", "Agent did not produce a report; escalated."),
            root_cause=root_cause(a, self.world),
            evidence=a.get("evidence", []),
            timeline=[e.to_dict() for e in self.timeline],
            actions=[x.to_dict() for x in self.actions],
            ruled_out=a.get("ruled_out", []),
            residual_risk=a.get("residual_risk", []),
            follow_ups=follow,
            escalation={
                "paged": paged,
                "team": page.team if page else None,
                "page_id": page.page_id if page else None,
                "reason": self.forced_page_reason or "agent decision",
            },
            meta=meta,
            steps=[s.to_dict() for s in self.step_log],
            metrics=[m.to_dict() for m in metrics(self.world)],
            **schema3(a, status, paged, self.world, self.actions, bool(self.forced_page_reason)),
        )
        return report

    def _force_page(self, healthy: bool, conf: float, has_report: bool) -> None:
        """Page the platform team on the harness's own decision, and record why."""
        reasons = []
        if not healthy:
            reasons.append("alert metrics not verifiably back within SLO")
        if conf < self.policy.min_confidence:
            reasons.append(f"confidence {conf:.2f} < {self.policy.min_confidence}")
        if not has_report:
            reasons.append("no valid report (step budget or errors)")
        self.forced_page_reason = "harness-forced: " + "; ".join(reasons)
        summary = f"Autonomous agent could not close INC-20261202-0316: {self.forced_page_reason}"
        TOOLS["page_oncall"](self.world, Team.PLATFORM.value, PageSeverity.HIGH.value, summary)
        page = self.world.pages[-1]
        self._record_action(
            "page_oncall",
            {"team": Team.PLATFORM.value, "severity": PageSeverity.HIGH.value},
            f"paged as {page.page_id} (forced)",
            None,
        )
        self._say(
            self.steps,
            StepType.ACTION,
            StepCategory.FAILSAFE,
            f"{self.forced_page_reason} -> paged {Team.PLATFORM.value}",
            "page_oncall",
            final=True,
        )
