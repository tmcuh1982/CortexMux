"""Provider abstraction owned by CortexMux."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from types import TracebackType

from cortexmux.core.capabilities import ProviderCapability
from cortexmux.core.exceptions import UnsupportedTaskError
from cortexmux.core.types import TaskType
from cortexmux.schemas.common import HealthStatus, ModelInfo
from cortexmux.schemas.progress import ProgressCallback
from cortexmux.schemas.requests import CortexRequest
from cortexmux.schemas.responses import CortexResponse, StreamEvent


class BaseProvider(ABC):
    """Interface implemented by all network and deterministic providers."""

    name: str

    @abstractmethod
    async def healthcheck(self) -> HealthStatus:
        """Return current provider availability without raising for downtime."""

    @abstractmethod
    async def list_models(self) -> list[ModelInfo]:
        """List normalized models or engines."""

    def accepts_unlisted_model(self, model: str) -> bool:
        """Allow an API-supported model absent from discovery, when applicable."""
        return False

    @abstractmethod
    async def get_capabilities(self, model: str | None = None) -> list[ProviderCapability]:
        """Describe configured or introspected capabilities."""

    @abstractmethod
    def supports(self, task: TaskType, model: str | None = None) -> bool:
        """Return whether this provider accepts the task and optional model."""

    def supports_strict_json_schema(self, model: str | None) -> bool:
        """Return whether this model can use server-enforced JSON Schema."""
        return False

    @abstractmethod
    async def execute(self, request: CortexRequest) -> CortexResponse:
        """Execute one normalized request."""

    async def execute_with_progress(
        self,
        request: CortexRequest,
        on_progress: ProgressCallback,
    ) -> CortexResponse:
        """Execute a request, ignoring progress when the provider has no event support."""
        return await self.execute(request)

    async def stream(self, request: CortexRequest) -> AsyncIterator[StreamEvent]:
        """Stream a request when implemented by the provider."""
        raise UnsupportedTaskError(
            "Provider does not implement streaming for this request.",
            provider=self.name,
            task=request.task.value,
            request_id=request.request_id,
        )
        yield  # pragma: no cover

    async def close(self) -> None:
        """Release provider resources."""
        return None

    async def __aenter__(self) -> BaseProvider:
        """Enter the provider context."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close provider resources."""
        await self.close()
