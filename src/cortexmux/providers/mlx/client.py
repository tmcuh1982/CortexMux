"""Bounded HTTP transport for MLX chat completions."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, ConfigDict, Field

from cortexmux.core.bounded_http import read_bounded
from cortexmux.core.exceptions import (
    ConfigurationError,
    CortexMuxError,
    InferenceInterruptedError,
    ModelNotFoundError,
    ProviderCapacityError,
    ProviderInsufficientMemoryError,
    ProviderModelTooLargeError,
    ProviderResponseError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from cortexmux.providers.mlx.receipt import current_receipt
from cortexmux.providers.mlx.telemetry import read_snapshot
from cortexmux.queue import AttemptGuard, QueueConfig, ServerSnapshot, SQLiteQueue


class OMLXLimits(BaseModel):
    """Effective prompt window and generation default reported by oMLX."""

    model_config = ConfigDict(strict=True, frozen=True)
    max_context_window: int = Field(gt=0)
    max_tokens: int = Field(gt=0)


def validate_mlx_base_url(base_url: str) -> str:
    """Validate an explicit HTTP(S) MLX API URL without sensitive URL components."""
    try:
        parsed = urlsplit(base_url)
        port = parsed.port
    except ValueError:
        raise ConfigurationError("Invalid MLX URL or port.", provider="mlx") from None
    if port == 0:
        raise ConfigurationError("Invalid MLX port.", provider="mlx")
    if (
        not parsed.hostname
        or parsed.scheme not in {"http", "https"}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or parsed.path not in {"", "/", "/v1", "/v1/"}
    ):
        raise ConfigurationError(
            "MLX requires an HTTP(S) origin or /v1 URL without credentials, query or fragment.",
            provider="mlx",
        )
    return base_url.rstrip("/") + ("" if parsed.path.startswith("/v1") else "/v1")


class MLXClient:
    """Instance-owned client for non-streaming MLX requests."""

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        provider_name: str = "mlx",
        timeout: float = 120,
        coordinator: QueueConfig | None = None,
        before_attempt: AttemptGuard | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.base_url = validate_mlx_base_url(base_url)
        self._provider_name = provider_name
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=timeout, trust_env=False)
        self._api_key = api_key
        self._timeout = timeout
        self.queue = (
            SQLiteQueue(coordinator, "mlx:" + str(httpx.URL(self.base_url)))
            if coordinator
            else None
        )
        self._pending: set[asyncio.Task[Any]] = set()
        self._closed = False
        self._limits_lock = asyncio.Lock()
        self._limits_until = 0.0
        self._limits: dict[str, OMLXLimits] = {}
        self._before_attempt = before_attempt

    async def model_limits(self, model: str) -> OMLXLimits | None:
        """Read only unambiguous exact IDs from the bounded local status endpoint."""
        loop = asyncio.get_running_loop()
        async with self._limits_lock:
            if loop.time() >= self._limits_until:
                self._limits = {}
                try:
                    async with asyncio.timeout(3):
                        payload = await self._send("GET", "/models/status", timeout=3)
                except (TimeoutError, CortexMuxError):
                    payload = {}
                rows = payload.get("models")
                seen: set[str] = set()
                if isinstance(rows, list) and not payload.get("error"):
                    for row in rows:
                        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                            continue
                        name = row["id"]
                        if name in seen:
                            self._limits.pop(name, None)
                            continue
                        seen.add(name)
                        try:
                            self._limits[name] = OMLXLimits.model_validate(row)
                        except ValueError:
                            continue
                self._limits_until = loop.time() + (10 if self._limits else 1)
            return self._limits.get(model)

    async def complete(
        self,
        payload: dict[str, Any],
        *,
        request_id: str,
        timeout: float | None = None,
        private_audit: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Return one completed JSON response without exposing error bodies."""
        return await self._json_request(
            "POST",
            "/chat/completions",
            payload=payload,
            request_id=request_id,
            timeout=timeout,
            private_audit=private_audit,
        )

    async def embeddings(self, payload: dict[str, Any], *, request_id: str) -> dict[str, Any]:
        """Run an embedding batch through the same admission queue."""
        return await self._json_request(
            "POST", "/embeddings", payload=payload, request_id=request_id
        )

    async def evaluate(
        self, payload: dict[str, Any], *, request_id: str, timeout: float | None = None
    ) -> dict[str, Any]:
        """Evaluate a server-managed SystemOne model through the shared queue."""
        return await self._json_request(
            "POST", "/systemone", payload=payload, request_id=request_id, timeout=timeout
        )

    async def _json_request(
        self,
        method: str,
        path: str,
        *,
        payload: dict[str, Any] | None = None,
        request_id: str | None = None,
        timeout: float | None = None,
        private_audit: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        async def send() -> dict[str, Any]:
            receipt = current_receipt.get() if method == "POST" else None
            try:
                result = await self._send(
                    method,
                    path,
                    payload=payload,
                    request_id=request_id,
                    timeout=timeout,
                    private_audit=private_audit,
                )

                if receipt and payload:
                    receipt.observe(result, payload)
                return result
            except BaseException as exc:
                if receipt and receipt.attempts:
                    receipt.attempts[-1]["error"] = type(exc).__name__
                raise

        if self.queue is None or method != "POST" or payload is None:
            return await send()
        return await self.run_queued(
            str(payload.get("model", "")),
            send,
            retry=payload.get("stream", False) is False
            and not any(k in payload for k in ("tools", "functions")),
        )

    async def run_queued(
        self, model: str, send: Callable[[], Awaitable[dict[str, Any]]], *, retry: bool
    ) -> dict[str, Any]:
        """Run one workload using the same SQLite queue, probes and attempt guard."""
        if self._closed or self.queue is None:
            raise ProviderCapacityError("Unavailable MLX queue.")
        budgets = self.queue.c.stats_probe_budgets

        async def probe() -> ServerSnapshot:
            return await read_snapshot(self._client, self.base_url, self._api_key, budgets)

        receipt = current_receipt.get()
        task = asyncio.create_task(
            self.queue.run(
                model,
                send,
                before_attempt=self._before_attempt,
                queue_timeout=receipt.queue_timeout_seconds if receipt else None,
                inference_timeout=receipt.inference_timeout_seconds if receipt else None,
                probe=probe if budgets or self.queue.c.activity_policy != "off" else None,
                retry=retry,
            )
        )
        self._pending.add(task)
        try:
            return await task
        finally:
            self._pending.discard(task)

    async def _send(
        self,
        method: str,
        path: str,
        *,
        payload: dict[str, Any] | None = None,
        request_id: str | None = None,
        timeout: float | None = None,
        private_audit: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        context: dict[str, object] = {"provider": self._provider_name, "request_id": request_id}
        try:
            async with self._client.stream(
                method,
                f"{self.base_url}{path}",
                headers={"Authorization": f"Bearer {self._api_key}"} if self._api_key else {},
                json=payload,
                timeout=self._timeout if timeout is None else timeout,
                follow_redirects=False,
            ) as streamed:
                receipt = current_receipt.get()
                if receipt and method == "POST" and receipt.attempts:
                    receipt.attempts[-1]["status_code"] = streamed.status_code
                response_format = payload.get("response_format") if payload is not None else None
                schema_format = (
                    response_format.get("json_schema")
                    if isinstance(response_format, dict)
                    else None
                )
                warning = streamed.headers.get("warning", "").lower()
                if (
                    isinstance(schema_format, dict)
                    and schema_format.get("strict") is True
                    and (
                        "response_format strict json_schema not enforced" in warning
                        or "response_format not enforced" in warning
                    )
                ):
                    if private_audit is not None:
                        private_audit["status_code"] = streamed.status_code
                    raise ProviderResponseError(
                        "oMLX reported that it did not enforce the requested JSON Schema.",
                        **context,
                    )
                body = await read_bounded(
                    streamed,
                    context=context,
                    audit=private_audit,
                    limit=receipt.response_bytes if receipt and method == "POST" else 2_000_000,
                )
                response = httpx.Response(
                    streamed.status_code,
                    # aiter_bytes has already decoded any content encoding.
                    headers={
                        k: v
                        for k, v in streamed.headers.items()
                        if k not in {"content-encoding", "content-length"}
                    },
                    content=bytes(body),
                )
        except httpx.TimeoutException:
            raise ProviderTimeoutError("MLX request timed out.", **context) from None
        except httpx.RequestError:
            raise ProviderUnavailableError("MLX is unavailable.", **context) from None
        if private_audit is not None:
            private_audit.update(
                response_body=response.content,
                status_code=response.status_code,
                server_version_header=response.headers.get("x-mlx-vlm-version"),
            )
        if self.queue and method == "POST" and response.status_code in (200, 400, 507):
            _check_capacity(response)
        if response.status_code == 404:
            raise ModelNotFoundError("MLX model or endpoint was not found.", **context)
        if not response.is_success:
            retry_after = response.headers.get("retry-after", "").strip()
            if (
                response.status_code == 429
                and retry_after.isascii()
                and retry_after.isdigit()
                and len(retry_after) <= 9
            ):
                context["retry_after_seconds"] = int(retry_after)
            raise ProviderResponseError(
                "MLX returned an error response.",
                status_code=response.status_code,
                **context,
            )
        try:
            data = response.json()
        except (ValueError, RecursionError):
            raise ProviderResponseError("MLX returned malformed JSON.", **context) from None
        if not isinstance(data, dict):
            raise ProviderResponseError("MLX returned an unexpected JSON value.", **context)
        if self.queue and method == "POST" and data.get("error"):
            raise ProviderResponseError("Embedded MLX error.", **context)
        return data

    async def server_version(self, *, request_id: str, timeout: float | None) -> str | None:
        """Read the MLX-VLM version from the same origin's OpenAPI metadata."""
        context = {"provider": self._provider_name, "request_id": request_id}
        try:
            async with self._client.stream(
                "GET",
                f"{self.base_url.removesuffix('/v1')}/openapi.json",
                headers={"Authorization": f"Bearer {self._api_key}"} if self._api_key else {},
                timeout=self._timeout if timeout is None else timeout,
                follow_redirects=False,
            ) as streamed:
                body = await read_bounded(streamed, context=context)
                response = httpx.Response(streamed.status_code, content=body)
        except httpx.TimeoutException:
            raise ProviderTimeoutError("MLX metadata request timed out.", **context) from None
        except httpx.RequestError:
            raise ProviderUnavailableError("MLX metadata is unavailable.", **context) from None
        if response.status_code in {401, 403, 404, 405}:
            return None
        if response.is_success:
            try:
                document = response.json()
                info = document.get("info") if isinstance(document, dict) else None
                if isinstance(info, dict) and info.get("title") == "MLX-VLM Inference API":
                    version = info.get("version")
                    if isinstance(version, str) and version:
                        return version
            except (ValueError, RecursionError):
                pass
        raise ProviderResponseError("Invalid MLX-VLM server metadata.", **context)

    async def close(self) -> None:
        """Close only a client created by this instance."""
        self._closed = True
        pending = list(self._pending)
        for task in pending:
            task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        if self._owns_client:
            await self._client.aclose()


def _check_capacity(response: httpx.Response) -> None:
    """Recognize only bounded error envelopes, never generated choice text."""
    if len(response.content) > 16384:
        return
    try:
        data = response.json()
    except (ValueError, RecursionError):
        return
    if not isinstance(data, dict) or data.get("choices"):
        return
    error = data.get("error")
    status = response.status_code
    if status == 200 and not error:
        return
    kind = error.get("type") if isinstance(error, dict) else None
    message = error.get("message") if isinstance(error, dict) else error or data.get("detail")
    text = message.lower() if isinstance(message, str) else ""
    codes = (error.get("omlx_code"), error.get("code")) if isinstance(error, dict) else ()
    if "prefill_memory_aborted" in codes or any(
        signal in text for signal in ("aborted", "interrupted", "disconnected")
    ):
        raise InferenceInterruptedError("Unconfirmed inference interruption.", status_code=status)
    if kind == "ModelTooLargeError":
        raise ProviderModelTooLargeError("Static model limit.", status_code=status)
    if (
        "prefill_memory_exceeded" in codes
        or kind == "InsufficientMemoryError"
        or (
            text.startswith("cannot load ")
            and "projected memory" in text
            and "dynamic memory ceiling" in text
        )
        or text.startswith("omlx prefill memory guard rejected")
    ):
        raise ProviderInsufficientMemoryError("Memory admission refused.", status_code=status)
    if status == 200:
        raise ProviderResponseError("Embedded MLX error.", status_code=status)
