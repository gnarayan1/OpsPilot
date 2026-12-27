"""Versioned boundary between the runtime, model adapter, and tools."""
from dataclasses import dataclass
from typing import Any, Protocol

@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, Any]

@dataclass(frozen=True)
class Finish:
    diagnosis: str
    recommendation: str
    approval_required: bool = True

@dataclass(frozen=True)
class Observation:
    tool: str
    data: dict[str, Any]

class ModelAdapter(Protocol):
    # No hidden reasoning or provider-specific state is required by the runtime.
    def decide(self, task: str, observations: tuple[Observation, ...]) -> ToolCall | Finish:
        ...
