"""Safe, structured exception hierarchy."""

from __future__ import annotations


class CortexMuxError(Exception):
    """Base exception carrying non-sensitive diagnostic context."""

    def __init__(self, message: str, **context: object) -> None:
        super().__init__(message)
        self.message = message
        self.context = {key: value for key, value in context.items() if value is not None}

    _private_audit: dict[str, object] | None = None

    @property
    def private_audit(self) -> dict[str, object] | None:
        """Return sensitive provider diagnostics for explicit application use."""
        return self._private_audit

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-compatible diagnostic representation."""
        return {"error": type(self).__name__, "message": self.message, "context": self.context}


class ConfigurationError(CortexMuxError):
    """Configuration is invalid."""


class ProviderRegistrationError(CortexMuxError):
    """A provider cannot be registered."""


class ProviderNotFoundError(CortexMuxError):
    """A provider is not registered."""


class ProviderUnavailableError(CortexMuxError):
    """A provider endpoint is unavailable."""


class ProviderTimeoutError(CortexMuxError):
    """A provider request timed out."""


class ProviderResponseError(CortexMuxError):
    """A provider returned an invalid or failed response."""


class MCPProtocolError(CortexMuxError):
    """A local MCP server violated the bounded JSON-RPC protocol contract."""


class ModelNotFoundError(CortexMuxError):
    """A requested model is unavailable."""


class ModelSelectionError(CortexMuxError):
    """Routing cannot select one unambiguous model."""


class UnsupportedTaskError(CortexMuxError):
    """A provider does not support the requested task."""


class InvalidRequestError(CortexMuxError):
    """A normalized request is invalid."""


class StructuredOutputValidationError(CortexMuxError):
    """Structured model output failed validation."""


class StructuredStreamInterruptedError(ProviderResponseError):
    """A structured provider stream ended before its completion marker."""


class WorkflowValidationError(CortexMuxError):
    """A ComfyUI workflow or binding is invalid."""


class WorkflowExecutionError(CortexMuxError):
    """A ComfyUI workflow failed during execution."""


class DataSourceError(CortexMuxError):
    """A data source is invalid or unsafe."""


class DataAnalysisError(CortexMuxError):
    """A deterministic data operation failed."""


class MeasurementCalculationError(CortexMuxError):
    """An exact measurement context could not be prepared."""


class WebFetchError(CortexMuxError):
    """A web page could not be retrieved or decoded safely."""


class WebAccessDisabledError(WebFetchError):
    """Web access was requested without being explicitly enabled."""


class OptionalDependencyError(CortexMuxError):
    """A requested feature needs an optional dependency."""

    def __init__(self, package: str, extra: str) -> None:
        super().__init__(
            f"Optional dependency '{package}' is required; install cortexmux[{extra}].",
            package=package,
            extra=extra,
        )


class SecurityError(CortexMuxError):
    """A security policy rejected an operation."""


class MCPToolNotAllowedError(SecurityError):
    """An MCP tool or argument exceeded the CapitalForge read-only allowlist."""


class RemoteHostNotAllowedError(SecurityError):
    """A remote endpoint is blocked by the local-first policy."""


class OutputPathError(SecurityError):
    """An output path escapes its configured root or would overwrite a file."""


class ProviderCapacityError(CortexMuxError):
    """Coordination failed or the resource is quarantined."""


class ProviderQueueTimeoutError(ProviderCapacityError):
    """Admission or logical deadline expired."""


class ProviderQueueFullError(ProviderCapacityError):
    """The shared queue is full."""


class ProviderInsufficientMemoryError(ProviderCapacityError):
    """Server explicitly rejected inference before generation."""


class ProviderModelTooLargeError(ProviderCapacityError):
    """Model exceeds a static limit."""


class InferenceInterruptedError(ProviderResponseError):
    """The provider reported interruption without confirming release of capacity."""
