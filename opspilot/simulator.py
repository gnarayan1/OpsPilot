"""Read-only, synthetic incident tools. No AWS clients or external calls."""
import json
from pathlib import Path
from typing import Any
from .contracts import ToolCall

class ToolDenied(Exception):
    pass

class IncidentTools:
    READ_TOOLS = frozenset({"query_metrics", "query_logs", "deployment_history", "retrieve_runbook"})

    def __init__(self, fixture_path: Path):
        case = json.loads(fixture_path.read_text(encoding="utf-8"))
        if case.get("synthetic") is not True:
            raise ValueError("Only explicitly synthetic incidents are accepted")
        # Do not make benchmark labels available to the runtime or model.
        self.service = case["service"]
        self.metrics = dict(case["symptoms"])
        self.evidence = tuple(case["evidence"])

    def authorize(self, call: ToolCall) -> None:
        if call.name == "simulate_rollback":
            raise ToolDenied("Remediation is not supported in this read-only phase; human approval required")
        if call.name not in self.READ_TOOLS:
            raise ToolDenied("Tool is not allowlisted")
        if call.arguments != {"service": self.service}:
            raise ToolDenied("Invalid or out-of-scope tool arguments")

    def invoke(self, call: ToolCall) -> dict[str, Any]:
        self.authorize(call)  # Enforce again at the tool boundary.
        if call.name == "query_metrics":
            return {"service": self.service, **self.metrics}
        if call.name == "query_logs":
            return {"messages": [e["message"] for e in self.evidence if e["type"] == "log"]}
        if call.name == "deployment_history":
            return {"changes": [e["message"] for e in self.evidence if e["type"] == "deployment"]}
        if call.name == "retrieve_runbook":
            return {"steps": ["Correlate errors with recent changes", "Propose rollback only if evidence supports it", "Obtain human approval before any modification", "Verify metrics after remediation"], "approval_required": True}
        raise ToolDenied("Unknown tool")
