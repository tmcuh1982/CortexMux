"""MLX text, chat and verified JSON responses."""

from __future__ import annotations

import base64
import json
import re
from pathlib import Path
from time import perf_counter
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from cortexmux.behavior import BehaviorBinding
from cortexmux.core.behavior_runtime import execute_behavior, validate_bindings
from cortexmux.core.capabilities import ProviderCapability
from cortexmux.core.exceptions import (
    CortexMuxError,
    InvalidRequestError,
    ProviderResponseError,
    StructuredOutputValidationError,
    UnsupportedTaskError,
)
from cortexmux.core.images import load_image
from cortexmux.core.json_schema import validate_json_schema, validate_json_schema_definition
from cortexmux.core.types import MessageRole, TaskType
from cortexmux.providers.base import BaseProvider
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.providers.mlx.normalization import (
    normalize_json_object,
    parse_magistral,
    reject_constant,
)
from cortexmux.providers.mlx.schemas import MAGISTRAL_R1, MLXProfileBinding
from cortexmux.schemas.common import HealthStatus, ModelInfo, UsageMetadata
from cortexmux.schemas.requests import (
    ChatRequest,
    CortexRequest,
    StructuredOutputRequest,
    TextGenerationRequest,
    VisionRequest,
)
from cortexmux.schemas.responses import (
    ChatResponse,
    CortexResponse,
    StructuredResponse,
    StructuredVisionResponse,
    TextResponse,
    VisionResponse,
)

_TASKS = frozenset({TaskType.TEXT_GENERATION, TaskType.CHAT, TaskType.STRUCTURED_OUTPUT})


class MLXOptions(BaseModel):
    """Whitelisted Chat Completions sampling controls."""

    model_config = ConfigDict(extra="forbid", strict=True)

    behavior_profile: str | None = None
    capture_private: bool = False
    normalization: str = "profile"
    required_capabilities: list[str] = Field(default_factory=list)
    thinking_budget: int | None = Field(default=None, gt=0)
    compatibility_profile: str | None = None
    max_tokens: int | None = Field(default=None, gt=0)
    temperature: float | None = Field(default=None, ge=0, le=2, allow_inf_nan=False)
    top_p: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)


class MLXProvider(BaseProvider):
    """Route explicit model IDs to MLX without server-side tools."""

    name = "mlx"

    def __init__(
        self,
        client: MLXClient,
        *,
        models: list[str] | None = None,
        vision_model: str | None = None,
        name: str = "mlx",
        server_version: str | None = None,
        check_openapi_version: bool = False,
        compatibility_profiles: dict[str, MLXProfileBinding] | None = None,
        behavior_profiles: dict[str, BehaviorBinding] | None = None,
        strict_json_schema: bool = False,
        json_fence_models: tuple[str, ...] = (),
    ) -> None:
        self.name = name
        self.client = client
        self._server_version = server_version
        self._check_openapi_version = check_openapi_version
        self._profiles = dict(compatibility_profiles or {})
        self._behaviors = dict(behavior_profiles or {})
        validate_bindings(self._behaviors, self.name)
        if strict_json_schema and (
            not self._behaviors
            or any(binding.identity.server != "omlx" for binding in self._behaviors.values())
        ):
            raise InvalidRequestError("Strict JSON Schema requires explicit oMLX bindings.")
        self._json_fence_models = frozenset(json_fence_models)
        if self._json_fence_models.intersection(self._profiles.keys() | self._behaviors.keys()):
            raise InvalidRequestError("Configure JSON fences in the existing MLX profile.")
        self._strict_json_schema = strict_json_schema
        self._vision_model = vision_model if name == "mlx_vlm" else None
        self._models = tuple(
            dict.fromkeys(model for model in models or [] if not _is_private_selector(model))
        )

    async def healthcheck(self) -> HealthStatus:
        """Report configuration readiness without contacting the server."""
        return HealthStatus(
            provider=self.name,
            available=True,
            message="MLX is configured; connectivity has not been verified.",
        )

    async def list_models(self) -> list[ModelInfo]:
        """List configured default model IDs without contacting the server."""
        return [ModelInfo(name=name, provider=self.name) for name in self._models]

    def accepts_unlisted_model(self, model: str) -> bool:
        """Defer acceptance of an explicit model ID to the MLX API."""
        return bool(model.strip())

    async def get_capabilities(self, model: str | None = None) -> list[ProviderCapability]:
        """Describe the implemented non-streaming text tasks."""
        binding = self._behaviors.get(model or "")
        if binding is not None:
            tasks = frozenset(TaskType(t) for t in binding.profile.rules.tasks)
        elif self.name == "omlx":
            tasks = (
                frozenset({TaskType.STRUCTURED_OUTPUT})
                if model is None and self._behaviors
                else frozenset()
            )
        else:
            tasks = _TASKS | {TaskType.VISION} if self.supports(TaskType.VISION, model) else _TASKS
        return [
            ProviderCapability(
                provider=self.name,
                model=model,
                task_types=tasks,
                structured_output=TaskType.STRUCTURED_OUTPUT in tasks,
                locally_hosted=True,
            )
        ]

    def supports(self, task: TaskType, model: str | None = None) -> bool:
        """Return whether this adapter handles a task."""
        if self.name == "omlx":
            return task == TaskType.STRUCTURED_OUTPUT and (
                model in self._behaviors if model is not None else bool(self._behaviors)
            )
        if task == TaskType.VISION:
            return (
                self._vision_model is not None
                and model in (None, self._vision_model)
                and self._vision_model not in self._behaviors
            )
        return task in _TASKS

    def supports_strict_json_schema(self, model: str | None) -> bool:
        """Require an oMLX binding for this exact model."""
        binding = self._behaviors.get(model or "")
        return binding is not None and binding.identity.server == "omlx"

    async def execute(self, request: CortexRequest) -> CortexResponse:
        """Validate and normalize a completed text or JSON answer."""
        context = {"provider": self.name, "request_id": request.request_id}
        binding = self._behaviors.get(request.model or "")
        response_format = None
        if isinstance(request, StructuredOutputRequest) and (
            self._strict_json_schema or request.strict_json_schema
        ):
            if not self.supports_strict_json_schema(request.model):
                raise UnsupportedTaskError(
                    "Strict JSON Schema requires an oMLX binding for this model.", **context
                )
            if request.json_schema is None:
                raise InvalidRequestError("Strict JSON output requires a JSON Schema.", **context)
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": "cortexmux_output",
                    "strict": True,
                    "schema": request.json_schema,
                },
            }
        if binding is not None:
            return await execute_behavior(
                request,
                binding,
                provider=self.name,
                server_version=self._server_version,
                client=self.client,
                response_format=response_format,
                observe_version=(
                    lambda: self.client.server_version(
                        request_id=request.request_id, timeout=request.timeout
                    )
                )
                if self._check_openapi_version
                else None,
            )
        if self.name == "omlx":
            raise UnsupportedTaskError(
                "oMLX requires a bound structured output profile.", **context
            )
        if not self.supports(request.task, request.model) or not isinstance(
            request, (TextGenerationRequest, ChatRequest, StructuredOutputRequest, VisionRequest)
        ):
            raise UnsupportedTaskError("MLX does not implement this task.", **context)
        if not request.model or not request.model.strip():
            raise InvalidRequestError("MLX requests require a model.", **context)
        if isinstance(request, (TextGenerationRequest, ChatRequest)) and request.stream:
            raise UnsupportedTaskError("MLX streaming is not implemented.", **context)
        try:
            options = MLXOptions.model_validate(request.options)
        except ValidationError:
            raise InvalidRequestError("Invalid MLX request options.", **context) from None

        if options.behavior_profile is not None:
            raise InvalidRequestError("Requested behavior profile is not bound.", **context)
        if options.normalization != "profile" or options.capture_private:
            raise InvalidRequestError("This option requires a behavior profile.", **context)
        if not set(options.required_capabilities) <= {"structured_output"}:
            raise UnsupportedTaskError("Required capability is unavailable.", **context)
        if isinstance(request, StructuredOutputRequest) and request.think is not None:
            raise UnsupportedTaskError("MLX thinking controls are not implemented.", **context)
        if options.thinking_budget is not None:
            raise UnsupportedTaskError("MLX reasoning budget is not qualified.", **context)

        legacy_binding = self._profiles.get(request.model)
        compatible = (
            legacy_binding is not None
            and request.model == MAGISTRAL_R1.model
            and legacy_binding.profile == MAGISTRAL_R1.revision
            and self.name == MAGISTRAL_R1.provider
            and self._server_version == MAGISTRAL_R1.server_version
        )
        if options.compatibility_profile is not None and (
            not compatible or options.compatibility_profile != MAGISTRAL_R1.revision
        ):
            raise InvalidRequestError("Incompatible MLX compatibility profile.", **context)
        if compatible and options.max_tokens is None:
            raise InvalidRequestError("Qualified MLX calls require max_tokens.", **context)

        messages: list[dict[str, Any]] = []
        if isinstance(request, ChatRequest):
            for message in request.messages:
                if message.images or message.role == MessageRole.TOOL:
                    raise UnsupportedTaskError(
                        "MLX supports text-only chat without tools.", **context
                    )
                messages.append({"role": message.role.value, "content": message.content})
            if not any(message.role == MessageRole.USER for message in request.messages):
                raise InvalidRequestError("MLX chat requires a user message.", **context)
        elif isinstance(request, VisionRequest):
            messages.append(
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": request.prompt},
                        *(
                            _image_part(image, request.max_image_size_mb)
                            for image in request.images
                        ),
                    ],
                }
            )
        else:
            if request.system is not None:
                messages.append({"role": "system", "content": request.system})
            messages.append({"role": "user", "content": request.prompt})

        payload: dict[str, Any] = {
            "model": legacy_binding.selector if compatible and legacy_binding else request.model,
            "messages": messages,
            "stream": False,
            **options.model_dump(
                exclude_none=True,
                exclude={
                    "compatibility_profile",
                    "behavior_profile",
                    "capture_private",
                    "normalization",
                    "thinking_budget",
                    "required_capabilities",
                },
            ),
        }
        schema = (
            request.json_schema
            if isinstance(request, (StructuredOutputRequest, VisionRequest))
            else None
        )
        structured = isinstance(request, StructuredOutputRequest) or schema is not None
        if structured:
            if schema is not None:
                try:
                    validate_json_schema_definition(schema)
                except ValueError:
                    raise InvalidRequestError(
                        "Invalid or unsupported JSON Schema.", **context
                    ) from None
            messages.insert(
                0,
                {
                    "role": "system",
                    "content": "Return only valid JSON."
                    + (
                        " Match this JSON Schema: " + json.dumps(schema)
                        if schema is not None
                        else ""
                    ),
                },
            )

        if not compatible or legacy_binding is None:
            data = await self.client.complete(
                payload, request_id=request.request_id, timeout=request.timeout
            )
            return self._normalize(data, request, schema, structured)

        audit: dict[str, Any] = {
            "requested_model": request.model,
            "deployment_selector": legacy_binding.selector,
            "profile_revision": MAGISTRAL_R1.revision,
            "server_version": self._server_version,
        }
        started = perf_counter()
        try:
            if self._check_openapi_version:
                observed = await self.client.server_version(
                    request_id=request.request_id, timeout=request.timeout
                )
                audit["openapi_version"] = observed
                if observed is not None and observed != self._server_version:
                    raise ProviderResponseError("MLX server version mismatch.", **context)
            data = await self.client.complete(
                payload, request_id=request.request_id, timeout=request.timeout, private_audit=audit
            )
            audit.update(reported_model=data.get("model"), usage=data.get("usage"))
            choices = data.get("choices")
            if isinstance(choices, list) and choices and isinstance(choices[0], dict):
                audit["finish_reason"] = choices[0].get("finish_reason")
            for version in (data.get("server_version"), audit.get("server_version_header")):
                if version is not None and version != self._server_version:
                    raise ProviderResponseError("MLX server version mismatch.", **context)
            if data.get("model") not in (
                request.model,
                legacy_binding.selector,
                *legacy_binding.reported_selectors,
            ):
                raise ProviderResponseError("MLX returned an unexpected model identity.", **context)
            usage = data.get("usage")
            if isinstance(usage, dict) and (count := usage.get("completion_tokens")) is not None:
                if type(count) is not int or count < 0:
                    raise ProviderResponseError("MLX output token count is invalid.", **context)
                if options.max_tokens is not None and count > options.max_tokens:
                    raise ProviderResponseError("MLX exceeded the output token budget.", **context)
            response = self._normalize(data, request, schema, structured, qualified=True)
        except CortexMuxError as exc:
            audit["error"] = exc.to_dict()
            exc._private_audit = audit
            raise
        else:
            response._private_audit = audit
            return response
        finally:
            audit["duration_seconds"] = perf_counter() - started

    def _normalize(
        self,
        data: dict[str, Any],
        request: CortexRequest,
        schema: dict[str, Any] | None,
        structured: bool,
        *,
        qualified: bool = False,
    ) -> CortexResponse:
        content = _content(data, request.request_id, self.name)
        actual_model = data.get("model")
        metadata: dict[str, Any] = {}
        if qualified:
            metadata["compatibility_profile"] = MAGISTRAL_R1.revision
            metadata["finish_reason"] = "stop"
        elif isinstance(data.get("id"), str):
            metadata["provider_response_id"] = data["id"]

        parsed: Any = None
        if structured:
            try:
                if qualified:
                    parsed = parse_magistral(content)
                elif (
                    request.model in self._json_fence_models
                    and actual_model == request.model
                    and content.lstrip().startswith("```")
                ):
                    content, parsed, metadata["transformations"] = normalize_json_object(
                        content, json_fence=True
                    )
                else:
                    parsed = json.loads(content, parse_constant=reject_constant)
                if schema is not None:
                    validate_json_schema(parsed, schema)
            except (ValueError, RecursionError, re.error):
                raise StructuredOutputValidationError(
                    "MLX returned invalid structured output.",
                    provider=self.name,
                    request_id=request.request_id,
                ) from None
            if qualified:
                content = json.dumps(parsed, ensure_ascii=False)
        elif qualified and ("[THINK]" in content or "[/THINK]" in content):
            # Qualified free text must not export the reasoning prefix.
            raise ProviderResponseError(
                "Qualified MLX reasoning output requires a structured request.",
                provider=self.name,
                request_id=request.request_id,
            )

        common = {
            "provider": self.name,
            "model": (
                actual_model
                if not qualified
                and isinstance(actual_model, str)
                and not _is_private_selector(actual_model)
                else (
                    request.model
                    if request.model and not _is_private_selector(request.model)
                    else None
                )
            ),
            "request_id": request.request_id,
            "content": content,
            "usage": _usage(data),
            "raw_metadata": metadata,
        }
        if isinstance(request, StructuredOutputRequest):
            return StructuredResponse(**common, parsed=parsed)
        if isinstance(request, VisionRequest):
            if structured:
                return StructuredVisionResponse(**common, parsed=parsed)
            return VisionResponse(**common)
        if isinstance(request, ChatRequest):
            return ChatResponse(**common)
        return TextResponse(**common)

    async def close(self) -> None:
        """Close the instance-owned transport."""
        await self.client.close()


def _content(data: dict[str, Any], request_id: str, provider: str) -> str:
    context = {"provider": provider, "request_id": request_id}
    choices = data.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        raise ProviderResponseError("MLX response has invalid choices.", **context)
    choice = choices[0]
    message = choice.get("message")
    if choice.get("finish_reason") == "length":
        raise ProviderResponseError(
            "MLX response was truncated.", finish_reason="length", **context
        )
    if choice.get("finish_reason") != "stop" or not isinstance(message, dict):
        raise ProviderResponseError("MLX response is incomplete.", **context)
    content = message.get("content")
    if message.get("role") != "assistant" or not isinstance(content, str) or not content:
        raise ProviderResponseError("MLX response has no assistant text.", **context)
    if message.get("tool_calls"):
        raise ProviderResponseError("MLX returned an unexpected tool call.", **context)
    return content


def _is_private_selector(model: str) -> bool:
    return model.startswith(("/", "~", ".")) or "\\" in model or len(model.split("/")) > 2


def _image_part(image: Path | bytes | str, limit: int) -> dict[str, Any]:
    try:
        data = load_image(image, limit)
    except (OSError, ValueError, InvalidRequestError):
        raise InvalidRequestError("Invalid MLX vision image.") from None
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif data.startswith((b"GIF87a", b"GIF89a")):
        mime = "image/gif"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise InvalidRequestError("Unsupported MLX vision image format.")
    encoded = base64.b64encode(data).decode("ascii")
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{encoded}"}}


def _usage(data: dict[str, Any]) -> UsageMetadata | None:
    usage = data.get("usage")
    if not isinstance(usage, dict):
        return None

    def count(key: str) -> int | None:
        value = usage.get(key)
        return value if type(value) is int and value >= 0 else None

    return UsageMetadata(
        prompt_tokens=count("prompt_tokens"),
        completion_tokens=count("completion_tokens"),
        total_tokens=count("total_tokens"),
    )
