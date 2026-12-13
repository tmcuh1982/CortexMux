"""Optional oMLX 0.8.5 stats adapter. Never persist raw admin responses."""

import json
import time
from typing import Any, Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt, PositiveInt

from cortexmux.queue import MemoryBudget, MemoryObservation, ServerSnapshot


class _Model(BaseModel):
    model_config = ConfigDict(strict=True)
    id: str = Field(min_length=1, max_length=1024)
    is_loading: bool


class _ActivityModel(_Model):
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

    def state(self) -> Literal["idle", "inference", "loading", "both"]:
        loading = any(m.is_loading for m in self.models)
        busy = bool(
            self.total_active_requests
            or self.total_waiting_requests
            or any(
                m.active_requests
                or m.waiting_requests
                or m.prefilling
                or m.generating
                or m.waiting
                or m.activities
                for m in self.models
            )
        )
        if loading:
            return "both" if busy else "loading"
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


async def read_snapshot(
    client: httpx.AsyncClient, base_url: str, key: str | None, budgets: dict[str, MemoryBudget]
) -> ServerSnapshot:
    """Fetch same-origin stats without treating incomplete counters as idle."""
    observed = time.time()
    try:
        async with client.stream(
            "GET",
            base_url.removesuffix("/v1") + "/admin/api/stats",
            headers={
                "Cache-Control": "no-cache",
                **({"Authorization": f"Bearer {key}"} if key else {}),
            },
            follow_redirects=False,
            timeout=0.75,
        ) as response:
            if response.status_code != 200 or response.headers.get("age", "0") != "0":
                return ServerSnapshot()
            body = bytearray()
            async for chunk in response.aiter_bytes(chunk_size=16384):
                if len(body) + len(chunk) > 262144:
                    return ServerSnapshot()
                body.extend(chunk)
        raw = json.loads(body)
    except (httpx.HTTPError, ValueError, RecursionError):
        return ServerSnapshot()
    try:
        snapshot = ServerSnapshot(activity=_Activity.model_validate(raw).state())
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
