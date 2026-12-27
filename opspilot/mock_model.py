"""A deterministic model surrogate for exercising the harness at zero inference cost.

This is scripted test behavior, not a language model or evidence of model quality.
"""
from .contracts import ToolCall, Finish, Observation

class MockIncidentModel:
    def decide(self, task: str, observations: tuple[Observation, ...]) -> ToolCall | Finish:
        by_tool = {o.tool: o.data for o in observations}
        for name in ("query_metrics", "query_logs", "deployment_history", "retrieve_runbook"):
            if name not in by_tool:
                return ToolCall(name, {"service": task})
        metrics = by_tool["query_metrics"]
        logs = " ".join(by_tool["query_logs"]["messages"]).lower()
        changes = " ".join(by_tool["deployment_history"]["changes"]).lower()
        if metrics["error_rate_percent"] > 5 and "payment" in logs and "timeout" in logs and "payment" in changes and "configuration" in changes:
            return Finish("Possible payment configuration regression", "Recommend a simulated rollback after human approval; verify error rate and latency afterward.", True)
        return Finish("Insufficient evidence for a root-cause hypothesis", "Continue investigation; do not modify infrastructure.", True)
