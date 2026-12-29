"""Server activity admission and recovery across local owners."""

import asyncio
from pathlib import Path

import httpx
import pytest

from cortexmux.core.exceptions import ProviderCapacityError, ProviderUnavailableError
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.queue import QueueConfig, ServerSnapshot, SQLiteQueue


def _stats(**changes: object) -> dict[str, object]:
    model = {
        "id": "external-secret",
        "is_loading": False,
        "active_requests": 0,
        "waiting_requests": 0,
        "prefilling": [],
        "generating": [],
        "waiting": [],
        "activities": [],
        **changes,
    }
    return {
        "total_active_requests": 0,
        "total_waiting_requests": 0,
        "model_memory_max": 123,
        "models": [model],
    }


@pytest.mark.parametrize(
    "change,event",
    [
        ({"is_loading": True}, "external_loading_detected"),
        ({"active_requests": 1}, "external_inference_detected"),
        ({"waiting_requests": 1}, "external_inference_detected"),
        ({"generating": [{"secret": "external-secret"}]}, "external_inference_detected"),
        ({"prefilling": [{}]}, "external_inference_detected"),
    ],
)
async def test_busy_then_idle(
    tmp_path: Path, change: dict, event: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = 1000.0
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    calls = []
    busy = asyncio.Event()

    def handle(request: httpx.Request) -> httpx.Response:
        calls.append(request.method)
        if request.method == "POST":
            return httpx.Response(200, json={"choices": [1]})
        busy.set()
        return httpx.Response(200, json=_stats(**change) if len(calls) == 1 else _stats())

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
        client = MLXClient(
            "http://localhost",
            client=http,
            coordinator=QueueConfig(path=tmp_path / "q", activity_policy="wait", queue_timeout=3),
        )
        task = asyncio.create_task(client.complete({"model": "m"}, request_id="id"))
        await asyncio.wait_for(busy.wait(), 1)
        assert client.queue
        for _ in range(50):
            if event in [e["event"] for e in client.queue.inspect()["events"]]:
                break
            await asyncio.sleep(0.01)
        else:
            pytest.fail("No external activity event")
        assert calls == ["GET"]
        now += 1.1
        await task
        assert calls == ["GET", "GET", "POST"]
        assert b"external-secret" not in (tmp_path / "q").read_bytes()


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(404),
        httpx.Response(200, json={}),
        httpx.Response(200, json=_stats(is_loading=None)),
        httpx.Response(200, json=_stats(), headers={"Age": "3"}),
        httpx.Response(200, json={**_stats(), "model_memory_max": 0}),
    ],
)
async def test_unavailable_never_confirms_idle(tmp_path: Path, response: httpx.Response) -> None:
    def handle(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        return response

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
        client = MLXClient(
            "http://localhost",
            client=http,
            coordinator=QueueConfig(path=tmp_path / "q", activity_policy="recover"),
        )
        with pytest.raises(ProviderCapacityError, match="confirmed"):
            await client.complete({"model": "m"}, request_id="id")


def test_recovery_is_fenced_and_requires_consecutive_idle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = 1000.0
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    config = QueueConfig(path=tmp_path / "q", activity_policy="recover", lease_seconds=10)
    first, second = SQLiteQueue(config, "gpu"), SQLiteQueue(config, "gpu")
    first._enter("old", "A", 2000)
    assert first._claim("old", True) == ""
    first._finish_probe("old", ServerSnapshot(activity="idle"))
    old = first._claim("old", True)
    assert old
    second._enter("new", "B", 2000)
    assert second._claim("new", True) is None
    now += 6
    assert second._claim("new", True) is None
    for state in ("idle", "loading", "idle", "unknown", "idle", "idle"):
        now += 5.1
        assert second._claim("new", True) == ""
        second._finish_probe("new", ServerSnapshot(activity=state))
        if state == "unknown":
            with pytest.raises(ProviderCapacityError):
                second._claim("new", True)
    token = second._claim("new", True)
    assert token and token != old
    with pytest.raises(ProviderCapacityError):
        first._transition("old", old, "inference_completed")
    events = [e["event"] for e in second.inspect()["events"]]
    assert events.count("idle_confirmation_pending") == 3
    assert events.count("lease_recovered") == 1


async def test_recover_after_disconnect_does_not_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = 1000.0
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    sent = []

    def handle(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json=_stats())
        sent.append(request.content)
        if len(sent) == 1:
            raise httpx.ReadError("closed")
        return httpx.Response(200, json={"choices": [1]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
        c = MLXClient(
            "http://localhost",
            client=http,
            coordinator=QueueConfig(
                path=tmp_path / "q", activity_policy="recover", max_queue_size=1, queue_timeout=10
            ),
        )
        with pytest.raises(ProviderUnavailableError):
            await c.complete({"model": "lost"}, request_id="a")
        task = asyncio.create_task(c.complete({"model": "next"}, request_id="b"))
        assert c.queue
        for _ in range(50):
            if any(e["event"] == "idle_confirmation_pending" for e in c.queue.inspect()["events"]):
                break
            await asyncio.sleep(0.01)
        assert len(sent) == 1
        now += 5.1
        await asyncio.wait_for(task, 2)
        assert len(sent) == 2 and b"next" in sent[1]
        assert not c.queue.inspect()["jobs"]


def test_stale_idle_and_manual_recovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    now = 1000.0
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    queue = SQLiteQueue(QueueConfig(path=tmp_path / "q", activity_policy="recover"), "group")
    queue._enter("one", "m", 2000)
    assert queue._claim("one", True) == ""
    queue._finish_probe("one", ServerSnapshot(activity="idle"))
    token = queue._claim("one", True)
    assert token
    queue._transition("one", token, "uncertain")
    queue._enter("two", "m", 2000)
    for elapsed in (0, 15):
        now += elapsed
        assert queue._claim("two", True) == ""
        queue._finish_probe("two", ServerSnapshot(activity="idle"))
        assert queue._claim("two", True) is None
    now += 5
    assert queue._claim("two", True) == ""
    queue.recover(token)
    queue._finish_probe("two", ServerSnapshot(activity="idle"))
    assert queue._claim("two", True) == ""
    assert sum(e["event"] == "lease_recovered" for e in queue.inspect()["events"]) == 1


def test_wait_mode_does_not_release_unknown_attempt(tmp_path: Path) -> None:
    queue = SQLiteQueue(QueueConfig(path=tmp_path / "q", activity_policy="wait"), "group")
    queue._enter("one", "m", 1e11)
    assert queue._claim("one", True) == ""
    queue._finish_probe("one", ServerSnapshot(activity="idle"))
    token = queue._claim("one", True)
    assert token
    queue._transition("one", token, "uncertain")
    queue._enter("two", "m", 1e11)
    with pytest.raises(ProviderCapacityError, match="reconciliation"):
        queue._claim("two", True)


def test_wait_through_missing_probes_after_loading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = 1000.0
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    queue = SQLiteQueue(QueueConfig(path=tmp_path / "q", activity_policy="wait"), "gpu")
    queue._enter("request", "qwen", 1100)
    for state in ("loading", "unknown", "unknown", "inference", "idle"):
        assert queue._claim("request", True) == ""
        queue._finish_probe("request", ServerSnapshot(activity=state))
        token = queue._claim("request", True)
        if state == "idle":
            assert token
        else:
            assert token is None
        now += 1.1
