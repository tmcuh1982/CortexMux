"""Per-call transport evidence, isolated across concurrent queue tasks."""

from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

from cortexmux.core.exceptions import ProviderResponseError
from cortexmux.queue import InferenceAttempt


@dataclass
class Receipt:
    """Collect only whitelisted metadata and explicitly authorized private text."""

    expected: str
    capture: bool
    attempts: list[dict[str, Any]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    private: dict[str, Any] = field(default_factory=dict, repr=False)

    queue_timeout_seconds: float | None = None
    inference_timeout_seconds: float | None = None
    response_bytes: int = 2_000_000
    allow_partial: bool = False
    partial_content: str | None = field(default=None, repr=False)

    def observe(self, data: dict[str, Any], payload: dict[str, Any]) -> None:
        """Validate reported identity before any provider can supply a default."""
        self.partial_content = None
        if data.get("model") != self.expected:
            self.metadata["identity_verified"] = False
            raise ProviderResponseError("Missing or unexpected physical model.")
        self.metadata.update(identity_verified=True, reported_model=self.expected)
        usage = data.get("usage")
        if isinstance(usage, dict):
            self.metadata["usage"] = {
                k: v
                for k, v in usage.items()
                if k
                in {
                    "prompt_tokens",
                    "completion_tokens",
                    "total_tokens",
                    "input_tokens",
                    "output_tokens",
                }
                and type(v) is int
                and v >= 0
            }
            details = usage.get("completion_tokens_details")
            count = details.get("reasoning_tokens") if isinstance(details, dict) else None
            self.metadata["reasoning_tokens"] = count if type(count) is int and count >= 0 else None
        choices = data.get("choices")
        if isinstance(choices, list) and len(choices) == 1 and isinstance(choices[0], dict):
            choice = choices[0]
            finish = choice.get("finish_reason")
            self.metadata["finish_reason"] = (
                finish if finish in ("stop", "length", "tool_calls", "content_filter") else None
            )
            msg = choice.get("message")
            if isinstance(msg, dict):
                self.metadata["reasoning_present"] = any(
                    isinstance(msg.get(k), str) and msg[k].strip()
                    for k in ("reasoning", "reasoning_content")
                )
                content = msg.get("content")
                if (
                    self.allow_partial
                    and finish == "length"
                    and msg.get("role") == "assistant"
                    and not msg.get("tool_calls")
                    and not msg.get("function_call")
                    and isinstance(content, str)
                    and content.strip()
                    and "<think>" not in content.lower()
                    and "[think]" not in content.lower()
                ):
                    self.partial_content = content
                if self.capture:
                    self.private = {
                        "messages": payload.get("messages"),
                        "message": {
                            k: msg[k]
                            for k in ("content", "reasoning", "reasoning_content")
                            if isinstance(msg.get(k), str)
                        },
                    }


current_receipt: ContextVar[Receipt | None] = ContextVar("mlx_receipt", default=None)


async def record_attempt(attempt: InferenceAttempt) -> None:
    """Retain the SQLite admission identifiers in the current request only."""
    receipt = current_receipt.get()
    if receipt is not None:
        receipt.attempts.append(attempt.model_dump())
