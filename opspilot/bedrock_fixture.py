"""Deterministic Converse-shaped transport. No boto3, credentials or network."""
import json
from .contracts import Finish, Observation
from .mock_model import MockIncidentModel


class FixtureConverseClient:
    def __init__(self):
        self.calls = 0
        self.count_calls = 0

    def count_tokens(self, **kwargs):
        self.count_calls += 1
        # Deliberately fake token count, not an actual tokenizer.
        return {"inputTokens": 500 + len(json.dumps(kwargs["input"])) // 4}

    def converse(self, **kwargs):
        self.calls += 1
        payload = json.loads(kwargs["messages"][0]["content"][0]["text"])
        decision = MockIncidentModel().decide(payload["task"], tuple(Observation(**o) for o in payload["observations"]))
        if isinstance(decision, Finish):
            name, args = "finish_investigation", {"diagnosis": decision.diagnosis, "recommendation": decision.recommendation}
        else:
            name, args = decision.name, decision.arguments
        counted = 500 + len(json.dumps({"converse": {key: kwargs[key] for key in ("system", "messages", "toolConfig")}})) // 4
        return {"stopReason": "tool_use", "output": {"message": {"role": "assistant", "content": [
            {"toolUse": {"toolUseId": f"fixture-{self.calls}", "name": name, "input": args}}]}},
            "usage": {"inputTokens": counted, "outputTokens": min(80, kwargs["inferenceConfig"]["maxTokens"])}}
