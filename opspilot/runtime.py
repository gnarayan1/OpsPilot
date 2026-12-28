"""Bounded synchronous execution loop, separate from the model and tools.

Local-only; limits are cooperative between calls, not a hard wall-clock interruption.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from time import monotonic
from typing import Any
from uuid import uuid4
from .contracts import Finish, ModelAdapter, Observation, ToolCall
from .simulator import IncidentTools, ToolDenied
from .cost_ledger import BudgetExceeded

@dataclass(frozen=True)
class RunLimits:
    max_model_calls: int = 10
    max_tool_calls: int = 15
    max_seconds: float = 120.0

    def __post_init__(self):
        if self.max_model_calls < 1 or self.max_tool_calls < 1 or self.max_seconds <= 0:
            raise ValueError("Run limits must be positive")

@dataclass(frozen=True)
class RunResult:
    run_id: str
    status: str
    result: Finish | None
    model_calls: int
    tool_calls: int
    estimated_cost_usd: str
    trace: tuple[dict[str, Any], ...]

class AgentHarness:
    def __init__(self, model: ModelAdapter, tools: IncidentTools, limits: RunLimits):
        self.model, self.tools, self.limits = model, tools, limits

    def run(self, service: str) -> RunResult:
        run_id = str(uuid4())
        started = monotonic()
        events: list[dict[str, Any]] = []
        observations: list[Observation] = []
        model_calls = tool_calls = 0

        def emit(event: str, **data: Any) -> None:
            events.append({"schema_version": 1, "run_id": run_id, "sequence": len(events) + 1,
                           "timestamp": datetime.now(timezone.utc).isoformat(), "event": event, **data})

        def end(status: str, result: Finish | None = None, reason: str | None = None) -> RunResult:
            emit("run_finished", status=status, reason=reason, model_calls=model_calls,
                 tool_calls=tool_calls, estimated_cost_usd="0.00", result=asdict(result) if result else None)
            return RunResult(run_id, status, result, model_calls, tool_calls, "0.00", tuple(events))

        def record_usage() -> None:
            snapshot = getattr(self.model, "usage_snapshot", None)
            if snapshot is not None:
                emit("model_usage", **snapshot())

        emit("run_started", service=service, mode=getattr(self.model, "mode", "synthetic_mock"), limits=asdict(self.limits))
        if service != self.tools.service:
            return end("blocked", reason="Service outside task scope")

        while model_calls < self.limits.max_model_calls:
            if monotonic() - started >= self.limits.max_seconds:
                return end("limit_exceeded", reason="Time budget exhausted")
            model_calls += 1
            try:
                decision = self.model.decide(service, tuple(observations))
            except BudgetExceeded as exc:
                record_usage()
                return end("limit_exceeded", reason=str(exc))
            except Exception as exc:
                record_usage()
                emit("model_error", error_type=type(exc).__name__)
                return end("error", reason="Model adapter failed")
            record_usage()
            if monotonic() - started >= self.limits.max_seconds:
                return end("limit_exceeded", reason="Time budget exhausted")
            if isinstance(decision, Finish):
                emit("decision_finished", diagnosis=decision.diagnosis, recommendation=decision.recommendation,
                     approval_required=decision.approval_required)
                return end("completed", decision)
            if not isinstance(decision, ToolCall):
                return end("error", reason="Invalid model response")
            emit("tool_proposed", tool=decision.name, arguments=decision.arguments)
            if tool_calls >= self.limits.max_tool_calls:
                return end("limit_exceeded", reason="Tool-call limit exhausted")
            try:
                self.tools.authorize(decision)
            except ToolDenied as exc:
                emit("authorization", tool=decision.name, outcome="deny", reason=str(exc))
                return end("blocked", reason=str(exc))
            emit("authorization", tool=decision.name, outcome="allow")
            tool_calls += 1
            try:
                data = self.tools.invoke(decision)
            except ToolDenied as exc:
                emit("tool_denied", tool=decision.name, reason=str(exc))
                return end("blocked", reason=str(exc))
            except Exception as exc:
                emit("tool_error", tool=decision.name, error_type=type(exc).__name__)
                return end("error", reason="Tool failed; no automatic retry")
            emit("tool_result", tool=decision.name, data=data)
            observations.append(Observation(decision.name, data))

        return end("limit_exceeded", reason="Model-call limit exhausted")
