"""Authenticated loopback inference service sharing one asynchronous CortexMux."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import secrets
import time
from collections import OrderedDict
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal
from uuid import uuid4

from platformdirs import user_config_dir
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import (
    ConfigurationError,
    CortexMuxError,
    InvalidRequestError,
    OptionalDependencyError,
    ProviderCapacityError,
    ProviderQueueFullError,
    ProviderQueueTimeoutError,
    ProviderResponseError,
    ProviderTimeoutError,
    StructuredOutputValidationError,
    UnsupportedTaskError,
)
from cortexmux.core.json_schema import validate_json_schema_definition
from cortexmux.core.types import MessageRole
from cortexmux.facade import CortexMux
from cortexmux.providers import mflux
from cortexmux.providers.mlx.provider import MLXProvider
from cortexmux.providers.mlx.receipt import Receipt, current_receipt, record_attempt
from cortexmux.providers.typesafe.provider import TypeSafeProvider
from cortexmux.schemas.common import ChatMessage
from cortexmux.schemas.decisions import DecisionQuestion
from cortexmux.schemas.requests import DecisionRequest, StructuredOutputRequest
from cortexmux.schemas.responses import DecisionResponse, StructuredResponse
from cortexmux.server_contracts import describe, studio_binding, vectors
from cortexmux.version import __version__

if TYPE_CHECKING:
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import Response

_LIMIT = 1_048_576


def server_token() -> str:
    """Load a dedicated bearer credential, never a provider key."""
    value = os.getenv("CORTEXMUX_SERVER_TOKEN")
    if value is None:
        path = Path(
            os.environ.get(
                "CORTEXMUX_SERVER_TOKEN_FILE",
                str(Path(user_config_dir("cortexmux")) / "server.token"),
            )
        ).expanduser()
        try:
            if path.stat().st_mode & 0o077:
                raise ConfigurationError("The server token file requires mode 0600.")
            value = path.read_text().strip()
        except OSError:
            raise ConfigurationError(
                "Set CORTEXMUX_SERVER_TOKEN or a private server.token file."
            ) from None
    if (
        not 32 <= len(value) <= 256
        or not value.isascii()
        or not value.isprintable()
        or " " in value
    ):
        raise ConfigurationError("Use a server token of 32 to 256 visible ASCII characters.")
    return value


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    model: str = Field(min_length=1, max_length=128)
    binding_id: str | None = Field(default=None, max_length=64)
    correlation_id: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{8,64}$")


class _Image(_Input, mflux.ImageOptions):
    pass


class _Edit(_Image):
    image_base64: str = Field(min_length=1, max_length=8388608)


class _Text(_Input):
    max_tokens: int | None = Field(None, ge=1)
    temperature: float | None = Field(None, ge=0, le=2)
    top_p: float | None = Field(None, gt=0, le=1)
    stream: Literal[False] = False


class _Message(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    role: Literal["user", "system", "assistant"]
    content: str = Field(min_length=1)


class _Chat(_Text):
    messages: list[_Message] = Field(min_length=1, max_length=4096)


class _Generate(_Text):
    prompt: str = Field(min_length=1)
    system: str | None = None


class _Structured(_Generate):
    queue_timeout_seconds: float | None = Field(None, gt=0, le=3600)
    inference_timeout_seconds: float | None = Field(None, gt=0, le=3600)
    json_schema: dict[str, Any]
    strict_json_schema: bool = False
    think: bool | None = None

    normalization: Literal["strict", "profile"] = "profile"
    capture_private: bool = False
    behavior_profile: str | None = Field(None, max_length=140, pattern=r"^[a-z0-9.-]+@[0-9]+$")


class _Vision(_Text):
    prompt: str = Field(min_length=1)
    image_base64: str = Field(min_length=1)


class _Embedding(_Input):
    input: str | list[str] = Field(min_length=1)


class _SystemOne(_Input):
    state: str | dict[str, Any] | list[Any]
    questions: dict[str, DecisionQuestion] = Field(min_length=1, max_length=64)


def _expanded_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """Inline only standalone local definitions with bounded expansion."""
    defs = schema.get("$defs", {})
    if not isinstance(defs, dict):
        raise ValueError
    remaining = 8192
    chars = 1_048_576

    def visit(value: Any, depth: int = 0) -> Any:
        nonlocal remaining, chars
        remaining -= 1
        if depth > 20 or remaining < 0 or chars < 0:
            raise ValueError("Exceeded schema budget")
        if isinstance(value, dict):
            if "$ref" in value:
                ref = value["$ref"]
                if len(value) != 1 or not isinstance(ref, str) or not ref.startswith("#/$defs/"):
                    raise ValueError
                key = ref[8:]
                if not key or "/" in key or "~" in key or not isinstance(defs.get(key), dict):
                    raise ValueError
                return visit(defs[key], depth + 1)
            if value.keys() & {"pattern", "allOf", "anyOf", "oneOf", "not", "uniqueItems", "$defs"}:
                raise ValueError
            chars -= sum(map(len, value))
            return {k: visit(v, depth + 1) for k, v in value.items()}
        if isinstance(value, list):
            return [visit(v, depth + 1) for v in value]
        if isinstance(value, str):
            chars -= len(value)
        return value

    result: dict[str, Any] = visit({k: v for k, v in schema.items() if k != "$defs"})
    if len(json.dumps(result, allow_nan=False)) > _LIMIT:
        raise ValueError
    validate_json_schema_definition(result)
    return result


async def _infer(mux: CortexMux, data: _Input) -> dict[str, Any]:
    config = mux.config.server
    if isinstance(data, _Image):
        root = config.mflux_root
        assert root is not None
        transport = mux.registry.get("mlx_vlm")
        assert isinstance(transport, MLXProvider)
        reference = (
            base64.b64decode(data.image_base64, validate=True) if isinstance(data, _Edit) else None
        )
        return await mflux.generate_image(
            transport.client, root.expanduser().absolute(), data, reference
        )
    target = config.models[data.model]
    provider = mux.registry.get(target.provider)
    assert isinstance(provider, MLXProvider)
    client = provider.client
    if isinstance(data, _Embedding):
        inputs = [data.input] if isinstance(data.input, str) else data.input
        if len(inputs) > 32 or any(not item.strip() for item in inputs):
            raise ValueError
        rid = str(uuid4())
        raw = await client.embeddings({"model": target.model, "input": inputs}, request_id=rid)
        return {"object": "list", "id": rid, "model": data.model, "data": vectors(raw, len(inputs))}
    if isinstance(data, _SystemOne):
        decision = await TypeSafeProvider.evaluate_questions(
            client, DecisionRequest(model=target.model, state=data.state, questions=data.questions)
        )
        assert isinstance(decision, DecisionResponse)
        return {
            "id": decision.request_id,
            "model": data.model,
            "answers": decision.model_dump(mode="json")["answers"],
        }
    assert isinstance(data, _Text)
    options: dict[str, Any] = {
        "model": target.model,
        "provider": target.provider,
        "max_tokens": data.max_tokens or min(target.max_tokens or config.max_tokens, 1024),
    }
    for key in ("temperature", "top_p"):
        if getattr(data, key) is not None:
            options[key] = getattr(data, key)
    if isinstance(data, _Vision):
        result_vision = await mux.avision(
            base64.b64decode(data.image_base64, validate=True), prompt=data.prompt, **options
        )
        return {
            "id": result_vision.request_id,
            "model": data.model,
            "content": result_vision.content,
        }
    if isinstance(data, _Chat):
        messages = [ChatMessage(role=MessageRole(m.role), content=m.content) for m in data.messages]
        chat = await mux.achat(messages=messages, **options)
        return {
            "object": "chat.completion",
            "id": chat.request_id,
            "created": int(time.time()),
            "model": data.model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": chat.content},
                    "finish_reason": "stop",
                }
            ],
            "usage": chat.usage.model_dump(exclude_none=True) if chat.usage else None,
        }
    if isinstance(data, _Structured):
        schema = _expanded_schema(data.json_schema)
        settings = getattr(mux.config.providers, target.provider)
        if target.studio_profile:
            binding = studio_binding(target.model, settings.server_version)
            provider = MLXProvider(
                client,
                name="omlx",
                server_version=settings.server_version,
                behavior_profiles={target.model: binding},
            )
        if data.behavior_profile or data.normalization != "profile":
            if not (target.studio_profile or target.model in settings.behavior_profiles):
                raise UnsupportedTaskError("No matching profile.")
            options["normalization"] = data.normalization
            if data.behavior_profile is not None:
                options["behavior_profile"] = data.behavior_profile
        options.pop("model")
        options.pop("provider")
        parsed = await provider.execute(
            StructuredOutputRequest(
                model=target.model,
                provider=provider.name,
                prompt=data.prompt,
                system=data.system,
                json_schema=schema,
                think=data.think,
                strict_json_schema=data.strict_json_schema,
                options=options,
            )
        )
        assert isinstance(parsed, StructuredResponse)
        return {
            "id": parsed.request_id,
            "model": data.model,
            "parsed": parsed.parsed,
            "behavior": (parsed.raw_metadata or {}).get("behavior"),
        }
    assert isinstance(data, _Generate)
    result = await mux.agenerate(data.prompt, system=data.system, **options)
    return {
        "object": "text_completion",
        "id": result.request_id,
        "created": int(time.time()),
        "model": data.model,
        "choices": [{"index": 0, "text": result.content, "finish_reason": "stop"}],
        "usage": result.usage.model_dump(exclude_none=True) if result.usage else None,
    }


def create_app(config: CortexMuxConfig, *, token: str | None = None) -> Starlette:
    """Create one ASGI application. Its lifespan owns provider cleanup."""
    try:
        from starlette.applications import Starlette
        from starlette.requests import ClientDisconnect
        from starlette.responses import JSONResponse, Response
        from starlette.routing import Route
    except ImportError:
        raise OptionalDependencyError("starlette", "server") from None
    secret = token if token is not None else server_token()
    if len(secret) < 32 or not secret.isascii() or not secret.isprintable() or " " in secret:
        raise ConfigurationError("Invalid server token.")
    aliases = config.server.models
    if not aliases:
        raise ConfigurationError("Configure [server.models] before serving.")
    for target in aliases.values():
        settings = getattr(config.providers, target.provider)
        if not settings.enabled or settings.coordinator is None:
            raise ConfigurationError("Each served provider needs an enabled SQLite coordinator.")
    catalog = {alias: describe(config, alias) for alias in aliases}
    if config.server.mflux_root is not None:
        settings = config.providers.mlx_vlm
        if (
            not settings.enabled
            or settings.coordinator is None
            or mflux.MODEL in catalog
            or not any(t.provider == "mlx_vlm" for t in aliases.values())
        ):
            raise ConfigurationError(
                "MFLUX requires a shared mlx_vlm queue and a free image alias."
            )
        mflux.validate_runtime(config.server.mflux_root.expanduser().absolute())
        catalog[mflux.MODEL] = mflux.describe_image()
    # Opt-in, bounded, process-local. Only the original caller knows the key.
    replies: OrderedDict[str, tuple[bytes, bytes, asyncio.TimerHandle]] = OrderedDict()

    history: OrderedDict[str, dict[str, Any]] = OrderedDict()
    mux = CortexMux(config, before_inference_attempt=record_attempt)
    pending = 0
    pending_bytes = 0

    async def capabilities(alias: str) -> dict[str, int | None] | None:
        target = aliases[alias]
        provider = mux.registry.get(target.provider)
        assert isinstance(provider, MLXProvider)
        limits = await provider.client.model_limits(target.model)
        if limits is None:
            return None
        return {
            "max_context_window": limits.max_context_window,
            "default_max_tokens": min(limits.max_tokens, target.max_tokens or limits.max_tokens),
            "omlx_default_max_tokens": limits.max_tokens,
            "policy_max_tokens": target.max_tokens,
            "text_body_bytes": config.server.text_body_bytes,
            "chat_messages": config.server.chat_messages,
        }

    @asynccontextmanager
    async def lifespan(app: Starlette) -> AsyncIterator[None]:
        async with mux:
            yield

    async def dispatch(request: Request) -> Response:
        nonlocal pending, pending_bytes
        audit: dict[str, Any] = {}
        receipt: Receipt | None = None

        def error(code: str, status: int) -> Response:
            result: dict[str, Any] = {"error": {"type": code, "message": code}}
            if receipt:
                audit.update(receipt.metadata, terminal=code)
                result["audit"] = audit
                if code == "output_truncated" and receipt.partial_content:
                    result["partial_content"] = receipt.partial_content
                if receipt.private:
                    result["private"] = receipt.private
            return JSONResponse(result, status_code=status, headers={"Cache-Control": "no-store"})

        auth = request.headers.getlist("authorization")
        if len(auth) != 1 or not secrets.compare_digest(
            auth[0].encode(), ("Bearer " + secret).encode()
        ):
            return error("unauthorized", 401)
        if request.method == "GET":
            if "correlation" in request.path_params:
                correlation = request.path_params["correlation"]
                entry = history.get(correlation)
                cached = replies.get(correlation)
                key = request.headers.get("x-cortexmux-recovery", "")
                if (
                    entry
                    and cached
                    and secrets.compare_digest(cached[0], hashlib.sha256(key.encode()).digest())
                ):
                    return Response(
                        cached[1],
                        media_type="application/json",
                        headers={"Cache-Control": "no-store"},
                    )
                return JSONResponse({"audit": entry}) if entry else error("unknown_request", 404)
            if request.url.path == "/health":
                return JSONResponse(
                    {"status": "ok", "pending": pending, "version": __version__, "contract": 2}
                )
            # Dynamic values must not invalidate pinned v2 binding hashes.
            dynamic = {
                name: await capabilities(name)
                for name, target in aliases.items()
                if target.omlx_limits
            }
            return JSONResponse(
                {
                    "object": "list",
                    "data": list(catalog.values()),
                    **({"capabilities": dynamic} if dynamic else {}),
                },
                headers={"Cache-Control": "no-store"},
            )
        if (
            request.headers.get("content-type", "").split(";")[0].strip().lower()
            != "application/json"
        ):
            return error("expected_json", 415)
        if pending >= config.server.max_requests:
            return error("server_busy", 429)
        pending += 1
        reserved = 0
        try:
            limit = 9 * _LIMIT if request.url.path == "/v1/images/edits" else _LIMIT
            if request.url.path in ("/v1/chat/completions", "/v1/completions", "/v1/structured"):
                limit = config.server.text_body_bytes
            body = bytearray()
            async with asyncio.timeout(15):
                async for part in request.stream():
                    if len(body) + len(part) > limit:
                        return error("body_too_large", 413)
                    if pending_bytes + len(part) > max(64 * _LIMIT, limit):
                        return error("server_busy", 429)
                    pending_bytes += len(part)
                    reserved += len(part)
                    body.extend(part)
            kinds: dict[str, type[_Input]] = {
                "/v1/chat/completions": _Chat,
                "/v1/completions": _Generate,
                "/v1/structured": _Structured,
                "/v1/vision": _Vision,
                "/v1/images/generations": _Image,
                "/v1/images/edits": _Edit,
                "/v1/embeddings": _Embedding,
                "/v1/systemone": _SystemOne,
            }
            data = kinds[request.url.path].model_validate_json(body)
            if data.model not in catalog:
                return error("unknown_model", 404)
            item = catalog[data.model]
            if data.binding_id is not None and data.binding_id != item["binding_id"]:
                return error("binding_mismatch", 409)
            operation = request.url.path.split("/")[2]
            if operation == "images":
                operation = request.url.path.removeprefix("/v1/")
            if operation not in item["operations"]:
                return error("unsupported_operation", 400)
            if isinstance(data, _Structured):
                if data.think is not None and data.think not in item["structured_think"]:
                    return error("unsupported_option", 400)
                if data.strict_json_schema and not item["strict_json_schema"]:
                    return error("unsupported_option", 400)
                if data.behavior_profile:
                    profile = item["structured_profile"]
                    if (
                        not profile
                        or data.behavior_profile != f"{profile['id']}@{profile['revision']}"
                    ):
                        return error("profile_mismatch", 409)
            capture = isinstance(data, _Structured) and data.capture_private
            if capture and not item["capture_private"]:
                return error("capture_forbidden", 403)
            if isinstance(data, _Chat) and len(data.messages) > config.server.chat_messages:
                return error("invalid_request", 400)
            if isinstance(data, _Text):
                target = aliases[data.model]
                if target.omlx_limits:
                    limits = await capabilities(data.model)
                    if limits is None:
                        return error("capabilities_unavailable", 503)
                    if (
                        target.max_tokens
                        and data.max_tokens
                        and data.max_tokens > target.max_tokens
                    ):
                        return error("token_limit", 400)
                    data.max_tokens = data.max_tokens or limits["default_max_tokens"]
                elif data.max_tokens and data.max_tokens > item["max_tokens"]:
                    return error("token_limit", 400)
            correlation = data.correlation_id or str(uuid4())
            if correlation in history:
                return error("duplicate_request", 409)
            receipt = Receipt(
                item["physical_model"],
                capture,
                queue_timeout_seconds=data.queue_timeout_seconds
                if isinstance(data, _Structured)
                else None,
                inference_timeout_seconds=data.inference_timeout_seconds
                if isinstance(data, _Structured)
                else None,
                response_bytes=config.server.text_response_bytes
                if isinstance(data, _Text)
                else 2_000_000,
                allow_partial=isinstance(data, _Chat)
                and request.headers.get("x-cortexmux-partial") == "1",
            )
            audit = {
                "correlation_id": correlation,
                "binding_id": item["binding_id"],
                "operation": operation,
                "provider": item["provider"],
                "alias": data.model,
                "attempts": receipt.attempts,
                "terminal": "pending",
            }
            if isinstance(data, _Chat):
                audit["max_tokens"] = data.max_tokens or min(item["max_tokens"], 1024)
            if isinstance(data, _Structured):
                audit.update(
                    strict_json_schema=data.strict_json_schema,
                    normalization="strict" if data.strict_json_schema else data.normalization,
                    think=data.think,
                )
            previous = replies.pop(correlation, None)
            if previous:
                previous[2].cancel()
            history[correlation] = audit
            if len(history) > 1024:
                del history[
                    next(key for key, value in history.items() if value["terminal"] != "pending")
                ]
            token = current_receipt.set(receipt)
            try:
                task = asyncio.create_task(_infer(mux, data))
            finally:
                current_receipt.reset(token)
            disconnected = asyncio.ensure_future(request.receive())
            try:
                await asyncio.wait((task, disconnected), return_when=asyncio.FIRST_COMPLETED)
                if not task.done():
                    audit["terminal"] = "disconnected_unknown"
                    return Response(status_code=499)
                output = task.result()
                audit.update(receipt.metadata, terminal="success", request_id=output["id"])
                if output.get("behavior"):
                    audit["behavior"] = output.pop("behavior")
                if (
                    isinstance(data, _Structured)
                    and data.think is True
                    and aliases[data.model].studio_profile
                    and not (audit.get("reasoning_present") or audit.get("reasoning_tokens"))
                ):
                    return error("reasoning_unconfirmed", 502)
                if "choices" in output:
                    output["choices"][0]["finish_reason"] = audit.get("finish_reason")
                if audit.get("usage") is not None:
                    output["usage"] = audit["usage"]
                output["audit"] = audit
                if receipt.private:
                    output["private"] = receipt.private
                response = JSONResponse(output, headers={"Cache-Control": "no-store"})
                key = request.headers.get("x-cortexmux-recovery", "")
                if (
                    len(key) == 64
                    and not capture
                    and not receipt.private
                    and isinstance(data, _Structured)
                    and len(response.body) <= 262144
                ):
                    if len(replies) >= 64:
                        replies.popitem(last=False)[1][2].cancel()
                    timer = asyncio.get_running_loop().call_later(
                        300, replies.pop, correlation, None
                    )
                    replies[correlation] = (
                        hashlib.sha256(key.encode()).digest(),
                        bytes(response.body),
                        timer,
                    )
                return response
            finally:
                task.cancel()
                disconnected.cancel()
                await asyncio.gather(task, disconnected, return_exceptions=True)
        except ClientDisconnect:
            return Response(status_code=499)
        except StructuredOutputValidationError as exc:
            audit["behavior"] = exc.context.get("behavior")
            return error("output_validation", 502)
        except UnsupportedTaskError:
            return error("unsupported_option", 400)
        except (
            ValidationError,
            ValueError,
            RecursionError,
            InvalidRequestError,
        ):
            return error("invalid_request", 400)
        except ProviderQueueFullError:
            return error("queue_full", 429)
        except ProviderQueueTimeoutError as exc:
            if (
                receipt is not None
                and receipt.queue_timeout_seconds is not None
                and not receipt.attempts
                and exc.context.get("attempts") == 0
                and exc.context.get("queue_id")
            ):
                audit.update(inference_started=False, queue_id=exc.context["queue_id"])
                return error("queue_timeout", 504)
            return error("timeout", 504)
        except (TimeoutError, ProviderTimeoutError):
            return error("timeout", 504)
        except ProviderCapacityError:
            return error("capacity_unavailable", 503)
        except CortexMuxError as exc:
            if (
                isinstance(exc, ProviderResponseError)
                and receipt
                and receipt.allow_partial
                and receipt.metadata.get("identity_verified") is True
                and receipt.metadata.get("finish_reason") == "length"
            ):
                return error("output_truncated", 422)
            if exc.context.get("behavior"):
                audit["behavior"] = exc.context["behavior"]
            return error(
                "identity_mismatch"
                if receipt and receipt.metadata.get("identity_verified") is False
                else type(exc).__name__,
                502,
            )
        except Exception:
            return error("internal_error", 500)
        finally:
            if audit.get("terminal") == "pending":
                audit["terminal"] = "disconnected_unknown"
            pending_bytes -= reserved
            pending -= 1

    routes = [
        Route(path, dispatch, methods=["GET"])
        for path in ("/health", "/v1/models", "/v1/requests/{correlation}")
    ]
    routes.extend(
        Route(path, dispatch, methods=["POST"])
        for path in (
            "/v1/chat/completions",
            "/v1/completions",
            "/v1/structured",
            "/v1/images/generations",
            "/v1/images/edits",
            "/v1/vision",
            "/v1/embeddings",
            "/v1/systemone",
        )
    )
    return Starlette(routes=routes, lifespan=lifespan)


def serve(config: CortexMuxConfig) -> None:
    """Run a single local worker without request logs or proxy header trust."""
    try:
        import uvicorn
    except ImportError:
        raise OptionalDependencyError("uvicorn", "server") from None
    uvicorn.run(
        create_app(config),
        host="127.0.0.1",
        port=config.server.port,
        access_log=False,
        proxy_headers=False,
        ws="none",
        timeout_graceful_shutdown=30,
    )
