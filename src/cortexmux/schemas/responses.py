"""Normalized response schemas."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, PrivateAttr

from cortexmux.core.serialization import dump_markdown, dump_yaml
from cortexmux.core.types import TaskType
from cortexmux.schemas.calculations import CalculationVerification
from cortexmux.schemas.common import ImageArtifact, RoutingMetadata, UsageMetadata
from cortexmux.schemas.decisions import DecisionAnswer


class CortexResponse(BaseModel):
    """Fields shared by every provider response."""

    task: TaskType
    provider: str
    model: str | None = None
    request_id: str
    routing: RoutingMetadata | None = None
    usage: UsageMetadata | None = None
    raw_metadata: dict[str, Any] | None = None

    _private_audit: dict[str, Any] | None = PrivateAttr(default=None)

    @property
    def private_audit(self) -> dict[str, Any] | None:
        """Return sensitive provider diagnostics for explicit application use."""
        return self._private_audit

    def to_yaml(self) -> str:
        """Export the complete response as YAML; requires ``cortexmux[yaml]``.

        Uses the same JSON-compatible values as ``model_dump(mode="json")``,
        including normalized metadata and validated structured data.
        """
        return dump_yaml(self.model_dump(mode="json"))

    def to_markdown(self) -> str:
        """Export the normalized response as a Markdown document."""
        return dump_markdown(self.model_dump(mode="json"))


class TextResponse(CortexResponse):
    """Normalized generated text."""

    task: Literal[TaskType.TEXT_GENERATION] = TaskType.TEXT_GENERATION
    content: str

    def to_markdown(self) -> str:
        """Return the generated text as Markdown without rewriting it."""
        return self.content


class ChatResponse(CortexResponse):
    """Normalized assistant chat response."""

    task: Literal[TaskType.CHAT] = TaskType.CHAT
    content: str
    role: str = "assistant"

    def to_markdown(self) -> str:
        """Return the assistant's text as Markdown without rewriting it."""
        return self.content


class StructuredResponse(CortexResponse):
    """Validated structured output."""

    task: Literal[TaskType.STRUCTURED_OUTPUT] = TaskType.STRUCTURED_OUTPUT
    content: str
    parsed: Any


class DecisionResponse(CortexResponse):
    """Typed probabilities for every question in a decision request."""

    task: Literal[TaskType.DECISION] = TaskType.DECISION
    answers: dict[str, DecisionAnswer] = Field(min_length=1)


class VisionResponse(CortexResponse):
    """Normalized image analysis output."""

    task: Literal[TaskType.VISION] = TaskType.VISION
    content: str

    def to_markdown(self) -> str:
        """Return the vision analysis as Markdown without rewriting it."""
        return self.content


class StructuredVisionResponse(VisionResponse):
    """Image analysis with locally validated structured output."""

    parsed: Any


class EmbeddingResponse(CortexResponse):
    """Normalized embedding vectors."""

    task: Literal[TaskType.EMBEDDING] = TaskType.EMBEDDING
    embeddings: list[list[float]]


class ImageGenerationResponse(CortexResponse):
    """Downloaded ComfyUI image artifacts."""

    task: Literal[TaskType.IMAGE_GENERATION] = TaskType.IMAGE_GENERATION
    images: list[ImageArtifact]
    prompt_id: str


class DataAnalysisResponse(CortexResponse):
    """Deterministic analysis, optional interpretation, and artifacts."""

    task: Literal[TaskType.DATA_ANALYSIS] = TaskType.DATA_ANALYSIS
    engine: str
    profile: dict[str, Any]
    results: list[dict[str, Any]] = Field(default_factory=list)
    report_markdown: str
    warnings: list[str] = Field(default_factory=list)
    plan: dict[str, Any] | None = None
    chart_paths: list[str] = Field(default_factory=list)
    interpretation: str | None = None
    unverified_interpretation: str | None = None
    calculation_verifications: list[CalculationVerification] = Field(default_factory=list)
    math_verification_passed: bool | None = None
    disclosure: dict[str, Any] = Field(default_factory=dict)

    def to_markdown(self) -> str:
        """Return the analysis report with the accepted interpretation, if any."""
        return self.report_markdown


class StreamChunk(BaseModel):
    """An incremental provider stream item."""

    request_id: str
    provider: str
    model: str | None = None
    content: str = ""
    done: bool = False
    usage: UsageMetadata | None = None
    raw_metadata: dict[str, Any] | None = None


class StructuredStreamChunk(BaseModel):
    """An unvalidated structured-output text fragment for draft display only."""

    event: Literal["chunk"] = "chunk"
    request_id: str
    provider: str
    model: str | None = None
    content: str


class StructuredStreamCompleted(BaseModel):
    """A complete structured output emitted only after final validation."""

    event: Literal["completed"] = "completed"
    request_id: str
    provider: str
    model: str | None = None
    content: str
    parsed: Any
    raw_metadata: dict[str, Any] | None = None
    usage: UsageMetadata | None = None


StructuredStreamEvent = StructuredStreamChunk | StructuredStreamCompleted
StreamEvent = StreamChunk | StructuredStreamEvent
