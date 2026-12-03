from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Message:
    role: str
    content: str


@dataclass(frozen=True)
class GenerationRequest:
    messages: list[Message]
    model_alias: str = "default"
    mission_id: str = "local-smoke-test"
    temperature: float = 0.2
    max_output_tokens: int = 1024
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class GenerationResponse:
    content: str
    provider: str
    model: str
    model_alias: str
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: float
    finish_reason: str | None = None
    estimated_cost_usd: float | None = None
    fallback_used: bool = False
