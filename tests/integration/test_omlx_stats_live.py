"""Read-only qualification against an explicitly selected oMLX deployment."""

import asyncio
import os

import httpx
import pytest

from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.security import validate_provider_url
from cortexmux.providers.mlx.client import validate_mlx_base_url
from cortexmux.providers.mlx.telemetry import DashboardMonitor, read_snapshot

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("CORTEXMUX_OMLX_STATS_CONFIG"),
        reason="Set CORTEXMUX_OMLX_STATS_CONFIG to a deployment approved for stats reads",
    ),
]


async def test_live_omlx_stats() -> None:
    """Issue a single stats GET without launching a model or writing to the queue."""
    config = CortexMuxConfig.load(path=os.environ["CORTEXMUX_OMLX_STATS_CONFIG"], environ={})
    provider = os.getenv("CORTEXMUX_OMLX_STATS_PROVIDER", "mlx")
    assert provider in ("mlx", "mlx_lm", "mlx_vlm", "omlx")
    mlx = getattr(config.providers, provider)
    assert mlx.enabled and mlx.coordinator
    monitor = mlx.coordinator.activity_policy != "off"
    assert monitor or mlx.coordinator.stats_probe_budgets
    url = validate_provider_url(
        validate_mlx_base_url(mlx.base_url),
        allow_remote_hosts=config.core.allow_remote_hosts,
        approved_hosts=config.core.approved_hosts,
    )
    key = mlx.api_key.get_secret_value() if mlx.api_key else os.getenv(mlx.api_key_env)
    if mlx.coordinator.dashboard:
        dashboard = DashboardMonitor(mlx.coordinator.dashboard)
        try:
            snapshot = await dashboard.snapshot(mlx.coordinator.stats_probe_budgets)
        finally:
            await dashboard.close()
    else:
        async with httpx.AsyncClient(trust_env=False) as client, asyncio.timeout(0.8):
            snapshot = await read_snapshot(client, url, key, mlx.coordinator.stats_probe_budgets)
    if monitor and snapshot.activity == "unknown":
        pytest.fail("No trustworthy activity counters.")
    if mlx.coordinator.stats_probe_budgets and not snapshot.memory:
        pytest.fail("No valid capacity signal. Check admin authorization, server schema and guard.")
