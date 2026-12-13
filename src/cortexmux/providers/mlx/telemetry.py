"""Optional oMLX 0.8.5 stats adapter. Never persist raw admin responses."""

import json
import time

import httpx
from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt, PositiveInt

from cortexmux.queue import MemoryBudget, MemoryObservation


class _Model(BaseModel):
    model_config = ConfigDict(strict=True)
    id: str = Field(min_length=1, max_length=1024)
    is_loading: bool


class _Pressure(BaseModel):
    model_config = ConfigDict(strict=True)
    enabled: bool
    current_bytes: NonNegativeInt


class _Stats(BaseModel):
    model_config = ConfigDict(strict=True)
    model_memory_max: PositiveInt
    memory_pressure: _Pressure
    models: list[_Model] = Field(max_length=512)


async def read_capacity(
    client: httpx.AsyncClient, base_url: str, key: str | None, budgets: dict[str, MemoryBudget]
) -> dict[str, MemoryObservation]:
    """Fetch bounded same-origin stats or return no forecasts if unavailable."""
    observed = time.time()
    try:
        async with client.stream(
            "GET",
            base_url.removesuffix("/v1") + "/admin/api/stats",
            headers={"Authorization": f"Bearer {key}"} if key else {},
            follow_redirects=False,
            timeout=0.75,
        ) as response:
            if response.status_code != 200:
                return {}
            body = bytearray()
            async for chunk in response.aiter_bytes(chunk_size=16384):
                if len(body) + len(chunk) > 262144:
                    return {}
                body.extend(chunk)
        stats = _Stats.model_validate(json.loads(body))
    except (httpx.HTTPError, ValueError, RecursionError):
        return {}
    if not stats.memory_pressure.enabled:
        return {}
    residents = {m.id for m in stats.models if not m.is_loading}
    return {
        name: MemoryObservation(
            observed_at=observed,
            ceiling=stats.model_memory_max,
            current=stats.memory_pressure.current_bytes,
            resident=name in residents,
            **budget.model_dump(),
        )
        for name, budget in budgets.items()
    }
