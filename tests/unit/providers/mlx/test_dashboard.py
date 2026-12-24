"""Offline qualification for the separate oMLX activity listener."""

import json
import ssl
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import ConfigurationError
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.providers.mlx.telemetry import DashboardMonitor, read_snapshot
from cortexmux.queue import DashboardConfig, MemoryBudget, QueueConfig, SQLiteQueue

CONFIG = DashboardConfig(
    port=18443, ca_file="ca", cert_file="crt", key_file="key", token_env="TEST_ADMIN_TOKEN"
)
BUDGETS = {"m": MemoryBudget(weights=40, additional_kv=3, prefill=2, margin=4)}


def activity(busy=False, loading=False):
    return {
        "active_models": {
            "total_active_requests": int(busy),
            "total_waiting_requests": 0,
            "model_memory_max": 100,
            "memory_pressure": {"enabled": True, "current_bytes": 64},
            "models": [
                {
                    "id": "m",
                    "is_loading": loading,
                    "idle_seconds": None if loading else 1.5,
                    "active_requests": int(busy),
                    "waiting_requests": 0,
                    "prefilling": [],
                    "generating": [{"secret": "private"}] if busy else [],
                    "waiting": [],
                    "activities": [],
                }
            ],
        }
    }


@pytest.mark.parametrize(
    ("busy", "loading", "state"),
    [
        (True, False, "inference"),
        (True, True, "both"),
        (False, True, "loading"),
        (False, False, "idle"),
    ],
)
async def test_nested_and_legacy(busy, loading, state):
    body = activity(busy, loading)
    for data in (body, body["active_models"]):

        def handler(request, data=data):
            assert request.url.path == "/admin/api/stats"
            return httpx.Response(200, json=data)

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            snapshot = await read_snapshot(client, "http://localhost/v1", None, BUDGETS)
        assert snapshot.activity == state
        assert snapshot.memory["m"].projected == (113 if loading else 73)
        assert "private" not in snapshot.model_dump_json()


def mock_dashboard(monkeypatch, handler):
    real = httpx.AsyncClient

    def make(**kwargs):
        assert kwargs["verify"].verify_mode == ssl.CERT_REQUIRED
        assert kwargs["verify"].check_hostname
        assert not kwargs["trust_env"] and not kwargs["follow_redirects"]
        return real(transport=httpx.MockTransport(handler))

    monkeypatch.setenv("TEST_ADMIN_TOKEN", "monitor-credential")
    monkeypatch.setattr(ssl.SSLContext, "load_verify_locations", lambda *a, **kw: None)
    monkeypatch.setattr(ssl.SSLContext, "load_cert_chain", lambda *a, **kw: None)
    monkeypatch.setattr(httpx, "AsyncClient", make)


async def test_split_listener_queue_and_close(tmp_path, monkeypatch):
    calls = []

    def infer(req):
        assert req.headers["authorization"] == "Bearer inference-credential"
        assert req.method == "POST" and req.url.port == 8081
        calls.append("inference")
        return httpx.Response(200, json={"choices": [1]})

    def observe(req):
        assert str(req.url) == "https://127.0.0.1:18443/admin/api/activity"
        assert req.method == "GET" and not req.content
        assert req.headers["authorization"] == "Bearer monitor-credential"
        calls.append("probe")
        return httpx.Response(200, json=activity(busy=len(calls) == 1))

    async with httpx.AsyncClient(transport=httpx.MockTransport(infer)) as upstream:
        mock_dashboard(monkeypatch, observe)
        config = QueueConfig(
            path=tmp_path / "q", dashboard=CONFIG, activity_policy="wait", queue_timeout=4
        )
        client = MLXClient(
            "http://127.0.0.1:8081",
            api_key="inference-credential",
            client=upstream,
            coordinator=config,
        )
        try:
            await client.complete({"model": "m"}, request_id="id")
        finally:
            await client.close()
        assert calls == ["probe", "probe", "inference"]
        assert client._monitor._client.is_closed and not upstream.is_closed
        for p in tmp_path.glob("q*"):
            assert b"credential" not in p.read_bytes() and b"private" not in p.read_bytes()


@pytest.mark.parametrize(
    "case",
    [
        "redirect",
        "401",
        "404",
        "missing",
        "stale",
        "old-date",
        "bad-date",
        "compressed",
        "flat",
        "truncated",
        "timeout",
        "huge",
    ],
)
async def test_dashboard_unknown(monkeypatch, case):
    calls = []

    def observe(req):
        calls.append(req.url)
        if case == "timeout":
            raise httpx.ReadTimeout("timeout")
        if case == "redirect":
            return httpx.Response(307, headers={"Location": "https://example.org"})
        if case.isdigit():
            return httpx.Response(int(case))
        if case == "truncated":
            return httpx.Response(200, content=b"{")
        data = activity()
        if case == "missing":
            data["active_models"] = None
        if case == "flat":
            data = data["active_models"]
        if case == "huge":
            data["pad"] = "x" * 262144
        headers = {"Age": "1" if case == "stale" else "0"}
        if case == "bad-date":
            headers["Date"] = "unknown"
        if case == "old-date":
            headers["Date"] = "Sat, 01 Jan 2000 00:00:00 GMT"
        if case == "compressed":
            headers["Content-Encoding"] = "other"
        return httpx.Response(200, json=data, headers=headers)

    mock_dashboard(monkeypatch, observe)
    monitor = DashboardMonitor(CONFIG)
    try:
        snap = await monitor.snapshot(BUDGETS)
        assert snap.activity == "unknown" and not snap.memory and len(calls) == 1
    finally:
        await monitor.close()


def test_dashboard_config_and_policy(tmp_path: Path, monkeypatch):
    monkeypatch.delenv(CONFIG.token_env, raising=False)
    with pytest.raises(ConfigurationError):
        DashboardMonitor(CONFIG)
    monkeypatch.setenv(CONFIG.token_env, "monitor-credential")
    with pytest.raises(ConfigurationError, match="TLS"):
        DashboardMonitor(CONFIG)
    with pytest.raises(ValidationError):
        DashboardConfig.model_validate({**CONFIG.model_dump(), "host": "other"})
    path = tmp_path / "provider.toml"
    path.write_text(
        "[providers.mlx.coordinator.dashboard]\n"
        + "\n".join(f"{k}={json.dumps(v)}" for k, v in CONFIG.model_dump().items())
    )
    cfg = CortexMuxConfig.load(path=path, environ={}).providers.mlx.coordinator
    assert cfg.dashboard == CONFIG
    assert SQLiteQueue(cfg, "a").policy != SQLiteQueue(QueueConfig(), "a").policy


async def test_disabled_no_credentials(monkeypatch):
    monkeypatch.delenv(CONFIG.token_env, raising=False)
    client = MLXClient("http://localhost", coordinator=QueueConfig(dashboard=CONFIG))
    assert client._monitor is None
    await client.close()


@pytest.mark.parametrize(
    ("seconds", "state"), [(0.0, "inference"), (None, "unknown"), (-1, "unknown"), (0.1, "idle")]
)
async def test_reservation_before_prefill(seconds, state):
    body = activity()
    body["active_models"]["models"][0]["idle_seconds"] = seconds
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda req: httpx.Response(200, json=body))
    ) as client:
        sample = await read_snapshot(client, "http://localhost", None, {})
    assert sample.activity == state
