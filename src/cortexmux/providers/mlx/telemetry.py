"""Optional oMLX stats and isolated activity adapters. Never persist raw admin responses."""

import asyncio
import json
import os
import ssl
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt, PositiveInt

from cortexmux.core.exceptions import ConfigurationError
from cortexmux.queue import DashboardConfig, MemoryBudget, MemoryObservation, ServerSnapshot


class _Model(BaseModel):
    model_config = ConfigDict(strict=True)
    id: str = Field(min_length=1, max_length=1024)
    is_loading: bool


class _ActivityModel(_Model):
    idle_seconds: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    active_requests: NonNegativeInt
    waiting_requests: NonNegativeInt
    prefilling: list[Any]
    generating: list[Any]
    waiting: list[Any]
    activities: list[Any]


class _Activity(BaseModel):
    model_config = ConfigDict(strict=True)
    total_active_requests: NonNegativeInt
    total_waiting_requests: NonNegativeInt
    models: list[_ActivityModel] = Field(max_length=512)
    # oMLX also emits an empty placeholder when its engine pool is absent.
    model_memory_max: PositiveInt

    def state(
        self, *, nested: bool = False
    ) -> Literal["idle", "inference", "loading", "both", "unknown"]:
        """Treat an engine reservation as busy even before generation counters rise."""
        loading = any(m.is_loading for m in self.models)
        busy = bool(
            self.total_active_requests
            or self.total_waiting_requests
            or any(
                m.active_requests
                or m.waiting_requests
                or (not m.is_loading and m.idle_seconds == 0)
                or m.prefilling
                or m.generating
                or m.waiting
                or m.activities
                for m in self.models
            )
        )
        if loading:
            return "both" if busy else "loading"
        # oMLX 0.8.7 holds idle_seconds at zero while an engine is in use.
        # Missing idle time cannot rule out a gap between loading and prefill.
        if nested and not busy and any(m.idle_seconds is None for m in self.models):
            return "unknown"
        return "inference" if busy else "idle"


class _Pressure(BaseModel):
    model_config = ConfigDict(strict=True)
    enabled: bool
    current_bytes: NonNegativeInt


class _Stats(BaseModel):
    model_config = ConfigDict(strict=True)
    model_memory_max: PositiveInt
    memory_pressure: _Pressure
    models: list[_Model] = Field(max_length=512)


class DashboardMonitor:
    """Read only the fixed local activity endpoint using independent credentials."""

    def __init__(self, config: DashboardConfig) -> None:
        token = os.environ.get(config.token_env, "")
        if not token or not token.isascii() or not token.isprintable() or " " in token:
            raise ConfigurationError("Missing or invalid dashboard credential.")
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.load_verify_locations(cafile=str(Path(config.ca_file).expanduser()))
            context.load_cert_chain(
                Path(config.cert_file).expanduser(),
                Path(config.key_file).expanduser(),
                password=b"",
            )
        except (OSError, ValueError, RuntimeError):
            raise ConfigurationError("Cannot load dashboard TLS credentials.") from None
        self._client = httpx.AsyncClient(verify=context, trust_env=False, follow_redirects=False)
        self._url = f"https://127.0.0.1:{config.port}/admin/api/activity"
        self._token = token

    async def snapshot(self, budgets: dict[str, MemoryBudget]) -> ServerSnapshot:
        """Return validated counters without retaining private activity details."""
        return await _read(self._client, self._url, self._token, budgets, nested=True)

    async def close(self) -> None:
        """Release the dashboard connection pool."""
        await self._client.aclose()


async def read_snapshot(
    client: httpx.AsyncClient, base_url: str, key: str | None, budgets: dict[str, MemoryBudget]
) -> ServerSnapshot:
    """Fetch same-origin stats without treating incomplete counters as idle."""
    return await _read(client, base_url.removesuffix("/v1") + "/admin/api/stats", key, budgets)


async def _read(
    client: httpx.AsyncClient,
    url: str,
    key: str | None,
    budgets: dict[str, MemoryBudget],
    *,
    nested: bool = False,
) -> ServerSnapshot:
    observed = time.time()
    try:
        async with (
            asyncio.timeout(0.75),
            client.stream(
                "GET",
                url,
                headers={
                    "Cache-Control": "no-cache",
                    "Accept-Encoding": "identity",
                    **({"Authorization": f"Bearer {key}"} if key else {}),
                },
                follow_redirects=False,
                timeout=0.75,
            ) as response,
        ):
            if (
                response.status_code != 200
                or response.headers.get("age", "0") != "0"
                or response.headers.get("content-encoding", "identity").lower() != "identity"
            ):
                return ServerSnapshot()
            # The dashboard shares the host clock. A cached reply can have
            # no Age header, so check the origin timestamp when supplied.
            if nested and "date" in response.headers:
                stamp = parsedate_to_datetime(response.headers["date"])
                if stamp.tzinfo is None or not -1 <= time.time() - stamp.timestamp() < 5:
                    return ServerSnapshot()
            body = bytearray()
            async for chunk in response.aiter_bytes(chunk_size=16384):
                if len(body) + len(chunk) > 262144:
                    return ServerSnapshot()
                body.extend(chunk)
        raw = json.loads(body)
        if not isinstance(raw, dict):
            return ServerSnapshot()
        nested = nested or "active_models" in raw
        if nested:
            raw = raw.get("active_models")
    except (OSError, httpx.HTTPError, ValueError, OverflowError, RecursionError):
        return ServerSnapshot()
    try:
        snapshot = ServerSnapshot(activity=_Activity.model_validate(raw).state(nested=nested))
    except ValueError:
        snapshot = ServerSnapshot()
    try:
        stats = _Stats.model_validate(raw)
    except ValueError:
        return snapshot
    if not stats.memory_pressure.enabled:
        return snapshot
    residents = {m.id for m in stats.models if not m.is_loading}
    memory = {
        name: MemoryObservation(
            observed_at=observed,
            ceiling=stats.model_memory_max,
            current=stats.memory_pressure.current_bytes,
            resident=name in residents,
            **budget.model_dump(),
        )
        for name, budget in budgets.items()
    }

    return ServerSnapshot(activity=snapshot.activity, memory=memory)


async def read_capacity(
    client: httpx.AsyncClient, base_url: str, key: str | None, budgets: dict[str, MemoryBudget]
) -> dict[str, MemoryObservation]:
    """Read memory forecasts independently of activity monitoring."""
    return (await read_snapshot(client, base_url, key, budgets)).memory
