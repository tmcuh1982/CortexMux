"""Simulated oMLX admin stats and group-wide admission."""

import asyncio
import json
import sqlite3
from pathlib import Path

import httpx
import pytest

from cortexmux.providers.mlx.client import MLXClient
from cortexmux.queue import MemoryBudget, QueueConfig, SQLiteQueue

BUDGET = MemoryBudget(weights=40, additional_kv=5, prefill=5, margin=5)
STATS = {
    "memory_pressure": {"enabled": True, "current_bytes": 60},
    "model_memory_max": 100,
    "models": [
        {"id": "hot", "is_loading": False, "activities": ["secret-activity"]},
        {"id": "cold", "is_loading": True},
    ],
}


async def test_shared_probe(tmp_path: Path) -> None:
    events = []
    probing = asyncio.Event()
    release = asyncio.Event()
    config = QueueConfig(
        path=tmp_path / "q", queue_timeout=1.5, stats_probe_budgets={"hot": BUDGET, "cold": BUDGET}
    )

    async def handle(req: httpx.Request) -> httpx.Response:
        assert req.headers["authorization"] == "Bearer secret-key"
        if req.method == "GET":
            assert str(req.url) == "http://localhost/admin/api/stats"
            assert not req.content
            events.append("stats")
            probing.set()
            await release.wait()
            return httpx.Response(200, json=STATS)
        payload = json.loads(req.content)
        assert set(payload) == {"model"}
        events.append(payload["model"])
        return httpx.Response(200, json={"choices": [1]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
        cold, hot = [
            MLXClient("http://localhost/v1", client=http, coordinator=config, api_key="secret-key")
            for _ in range(2)
        ]
        one = asyncio.create_task(cold.complete({"model": "cold"}, request_id="a"))
        await asyncio.wait_for(probing.wait(), 1)
        two = asyncio.create_task(hot.complete({"model": "hot"}, request_id="b"))
        assert cold.queue
        # The network wait must leave the database free for another owner.
        await asyncio.to_thread(cold.queue.inspect)
        release.set()
        await asyncio.gather(one, two)
        assert events == ["stats", "hot", "cold"]
        names = [e["event"] for e in cold.queue.inspect()["events"]]
        assert names.count("capacity_deferred") == 1
        assert names.count("probe_completed") == 1
        assert all(b"secret" not in p.read_bytes() for p in tmp_path.glob("q*"))


@pytest.mark.parametrize(
    "case",
    [
        "disabled",
        "denied",
        "redirect",
        "malformed",
        "large",
        "timeout",
        "zero",
        "off",
        "wrong_type",
    ],
)
async def test_optional_probe(tmp_path: Path, case: str) -> None:
    seen = []

    def respond(req: httpx.Request) -> httpx.Response:
        seen.append(req.method)
        assert req.url.host == "localhost"
        if req.method == "POST":
            return httpx.Response(200, json={"choices": [1]})
        if case == "denied":
            return httpx.Response(403)
        if case == "redirect":
            return httpx.Response(302, headers={"Location": "https://example.com"})
        if case == "malformed":
            return httpx.Response(200, content=b"not json")
        if case == "large":
            return httpx.Response(200, json={**STATS, "pad": "x" * 262144})
        if case == "timeout":
            raise httpx.ReadTimeout("timeout")
        if case == "off":
            return httpx.Response(
                200, json={**STATS, "memory_pressure": {"enabled": False, "current_bytes": 0}}
            )
        return httpx.Response(
            200, json={**STATS, "model_memory_max": 0 if case == "zero" else "100"}
        )

    config = QueueConfig(
        path=tmp_path / "q", stats_probe_budgets={} if case == "disabled" else {"cold": BUDGET}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http:
        client = MLXClient("http://localhost", client=http, coordinator=config)
        await client.complete({"model": "cold"}, request_id="a")
        assert seen == (["POST"] if case == "disabled" else ["GET", "POST"])
        assert client.queue
        events = client.queue.inspect()["events"]
        assert sum(e["event"] == "probe_unavailable" for e in events) == int(case != "disabled")


def test_upgrade_v2(tmp_path: Path) -> None:
    config = QueueConfig(path=tmp_path / "q")
    q = SQLiteQueue(config, "gpu")
    q._enter("one", "hot", 1e11)
    db = sqlite3.connect(config.path)
    try:
        db.execute("DROP TABLE probes")
        db.execute("PRAGMA user_version=2")
        db.commit()
    finally:
        db.close()
    assert q.inspect()["jobs"][0]["id"] == "one"
    assert q._claim("one")
