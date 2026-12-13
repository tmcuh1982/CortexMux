"""Shared queue regression tests."""

import asyncio
from pathlib import Path

import httpx
import pytest

from cortexmux.core.exceptions import (
    ProviderCapacityError,
    ProviderInsufficientMemoryError,
    ProviderModelTooLargeError,
    ProviderQueueFullError,
    ProviderQueueTimeoutError,
    ProviderResponseError,
)
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.queue import QueueConfig, SQLiteQueue


async def test_retry(tmp_path: Path) -> None:
    bodies = []

    def respond(request: httpx.Request) -> httpx.Response:
        bodies.append(request.content)
        if len(bodies) == 1:
            return httpx.Response(
                507,
                json={"detail": "Cannot load I: projected memory exceeds dynamic memory ceiling"},
            )
        return httpx.Response(200, json={"choices": ["secret-response"]})

    config = QueueConfig(path=tmp_path / "q", delays=(0.01,))
    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http:
        client = MLXClient(
            "http://localhost", client=http, coordinator=config, api_key="secret-key"
        )
        await client.complete(
            {"model": "secret-model", "prompt": "secret-text", "think": False},
            request_id="secret-id",
        )
        assert len(bodies) == 2 and bodies[0] == bodies[1] and b"coordinator" not in bodies[0]
        assert client.queue
        snapshot = client.queue.inspect()
        assert not snapshot["jobs"]
        assert [e["event"] for e in snapshot["events"]].count("retry_scheduled") == 1
        assert all(b"secret" not in p.read_bytes() for p in tmp_path.glob("q*"))


@pytest.mark.parametrize(
    ("status", "body", "error"),
    [
        (507, {"error": {"type": "ModelTooLargeError"}}, ProviderModelTooLargeError),
        (400, {"detail": "Invalid JSON schema"}, ProviderResponseError),
        (
            400,
            {"detail": "oMLX prefill memory guard rejected this prompt"},
            ProviderInsufficientMemoryError,
        ),
        (
            200,
            {"error": {"message": "Request aborted: process memory limit exceeded"}},
            ProviderResponseError,
        ),
        (507, {}, ProviderResponseError),
        (429, {}, ProviderResponseError),
        (401, {}, ProviderResponseError),
    ],
)
async def test_no_replay(tmp_path: Path, status: int, body: dict, error: type[Exception]) -> None:
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda r: httpx.Response(status, json=body))
    ) as http:
        client = MLXClient(
            "http://localhost", client=http, coordinator=QueueConfig(path=tmp_path / "q")
        )
        with pytest.raises(error) as caught:
            await client.complete({"model": "m", "tools": []}, request_id="id")
        assert caught.value.context["attempts"] == 1


def test_order_and_fence(tmp_path: Path) -> None:
    q = SQLiteQueue(QueueConfig(path=tmp_path / "q", max_batch=2, max_queue_size=4), "g")
    for key, m in enumerate("QIQQ"):
        q._enter(str(key), m, 1e11)
    with pytest.raises(ProviderQueueFullError):
        q._enter("4", "I", 1e11)
    for key in "0213":
        token = q._claim(key)
        assert token
        q._transition(key, token, "inference_completed")
        with pytest.raises(ProviderCapacityError):
            q._transition(key, token, "inference_completed")
    with pytest.raises(ProviderCapacityError):
        SQLiteQueue(QueueConfig(path=tmp_path / "q"), "g").inspect()


async def test_quarantine(tmp_path: Path) -> None:
    q = SQLiteQueue(QueueConfig(path=tmp_path / "q", queue_timeout=0.2), "g")
    started = asyncio.Event()

    async def stalled() -> None:
        started.set()
        await asyncio.sleep(10)

    task = asyncio.create_task(q.run("q", stalled))
    await started.wait()
    with pytest.raises(ProviderQueueTimeoutError):
        await q.run("i", stalled)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    with pytest.raises(ProviderCapacityError):
        await q.run("i", stalled)
    q.recover(str(q.inspect()["jobs"][0]["token"]))
    assert not q.inspect()["jobs"]


def test_forecast(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from cortexmux.queue import MemoryObservation

    now = 1000.0
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    q = SQLiteQueue(QueueConfig(path=tmp_path / "q"), "gpu")
    sample = MemoryObservation(
        observed_at=now,
        ceiling=100,
        current=60,
        weights=40,
        resident=False,
        additional_kv=5,
        prefill=5,
        margin=5,
    )
    assert sample.projected == 115
    q.observe("I", sample)
    q.observe("Q", sample.model_copy(update={"resident": True}))
    q._enter("one", "I", 1100)
    q._enter("two", "Q", 1100)
    assert q._claim("one") is None
    token = q._claim("two")
    assert token
    q._transition("two", token, "inference_completed")
    now += 6
    assert q._claim("one")


def _crash(path: Path, active: bool) -> None:
    import os

    q = SQLiteQueue(QueueConfig(path=path, lease_seconds=1), "gpu")
    q._enter("dead", "m", 1e11)
    if active:
        token = q._claim("dead")
        assert token
        q._transition("dead", token, "inference_started")
    os._exit(17)


@pytest.mark.parametrize("active", [True, False])
def test_process_death(tmp_path: Path, active: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    import multiprocessing
    import time

    path = tmp_path / "q"
    child = multiprocessing.get_context("spawn").Process(target=_crash, args=(path, active))
    child.start()
    child.join(15)
    assert child.exitcode == 17
    later = time.time() + 2
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: later)
    q = SQLiteQueue(QueueConfig(path=path, lease_seconds=1), "gpu")
    q._enter("new", "m", 1e11)
    if active:
        with pytest.raises(ProviderCapacityError):
            q._claim("new")
        old = str(q.inspect()["jobs"][0]["token"])
        q.recover(old)
    assert q._claim("new")
    if active:
        with pytest.raises(ProviderCapacityError):
            q._transition("dead", old, "inference_completed")


@pytest.mark.parametrize("provider", ["mlx", "mlx_lm", "mlx_vlm"])
async def test_cli(tmp_path: Path, provider: str) -> None:
    import json

    from typer.testing import CliRunner

    from cortexmux.cli.main import app

    path = tmp_path / "jobs"
    cfg = tmp_path / "config.toml"
    cfg.write_text(f'[providers.{provider}.coordinator]\npath="{path}"\nresource_group="gpu"\n')
    q = SQLiteQueue(QueueConfig(path=path, resource_group="gpu"), "gpu")
    await q.run("secret", lambda: asyncio.sleep(0.01))
    key = str(q.inspect()["events"][0]["id"])
    for args in [["list"], ["status"], ["inspect", key], ["metrics"]]:
        res = CliRunner().invoke(app, ["queue", "--config", str(cfg), *args])
        assert res.exit_code == 0, res.output
        assert "secret" not in res.output
        data = json.loads(res.output)
        if args == ["metrics"]:
            assert data["successful_total_s"]["n"] == 1
            assert data["attempt_s"]["mean"] >= 0.01


async def test_guard_rechecks_retry(tmp_path: Path) -> None:
    from cortexmux.queue import InferenceAttempt

    attempts: list[InferenceAttempt] = []
    calls = []

    async def guard(attempt: InferenceAttempt) -> None:
        attempts.append(attempt)
        if attempt.number == 2:
            raise RuntimeError("suspended")

    def refuse(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(507, json={"error": {"type": "InsufficientMemoryError"}})

    async with httpx.AsyncClient(transport=httpx.MockTransport(refuse)) as http:
        client = MLXClient(
            "http://localhost",
            client=http,
            before_attempt=guard,
            coordinator=QueueConfig(path=tmp_path / "q", delays=(0.01,)),
        )
        with pytest.raises(ProviderCapacityError, match="guard") as caught:
            await client.complete({"model": "m"}, request_id="id")
        assert caught.value.context["attempts"] == len(calls) == 1
        assert attempts[0].queue_id == attempts[1].queue_id
        assert attempts[0].attempt_id != attempts[1].attempt_id
        assert client.queue and not client.queue.inspect()["jobs"]


async def test_long_call_and_groups(tmp_path: Path) -> None:
    c = QueueConfig(path=tmp_path / "q", lease_seconds=1)
    first, second = SQLiteQueue(c, "a"), SQLiteQueue(c, "b")

    async def check() -> None:
        await asyncio.sleep(1.2)
        assert await second.run("m", lambda: asyncio.sleep(0, result=42)) == 42
        first._enter("later", "m", 1e11)
        assert first._claim("later") is None

    await first.run("m", check)
    assert first._claim("later")


@pytest.mark.parametrize("failure", ["disconnect", "interrupted", "oversized", "mixed"])
async def test_ambiguous_response(tmp_path: Path, failure: str) -> None:
    from cortexmux.core.exceptions import CortexMuxError

    calls = []

    def respond(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if failure == "disconnect":
            raise httpx.ReadError("closed")
        detail = {
            "type": "InsufficientMemoryError",
            "message": "aborted" if failure == "interrupted" else "x",
        }
        return httpx.Response(
            200,
            json={
                "error": detail,
                "choices": [1] if failure == "mixed" else [],
                "pad": "x" * 17000 if failure == "oversized" else "",
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http:
        client = MLXClient(
            "http://localhost",
            client=http,
            coordinator=QueueConfig(path=tmp_path / "q", delays=(0.01,)),
        )
        with pytest.raises(CortexMuxError):
            await client.complete({"model": "m"}, request_id="id")
        assert len(calls) == 1 and client.queue
        assert bool(client.queue.inspect()["jobs"]) == (failure in {"disconnect", "interrupted"})


async def test_failed_heartbeat_quarantines(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    q = SQLiteQueue(QueueConfig(path=tmp_path / "q"), "gpu")
    failed = asyncio.Event()

    async def broken(key: str, token: str) -> None:
        failed.set()
        raise ProviderCapacityError("offline")

    monkeypatch.setattr(q, "_heartbeat", broken)
    with pytest.raises(ProviderCapacityError, match="renewal failed"):
        await q.run("m", failed.wait)
    assert q.inspect()["jobs"][0]["lease"] == 0


async def test_encoded_response_and_rate_limit(tmp_path: Path) -> None:
    import gzip

    replies = iter(
        [
            httpx.Response(429, headers={"Retry-After": "10"}),
            httpx.Response(
                200, headers={"Content-Encoding": "gzip"}, content=gzip.compress(b'{"choices":[1]}')
            ),
        ]
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(lambda req: next(replies))) as http:
        client = MLXClient(
            "http://localhost", client=http, coordinator=QueueConfig(path=tmp_path / "q")
        )
        with pytest.raises(ProviderResponseError) as caught:
            await client.complete({"model": "m"}, request_id="a")
        assert caught.value.context["retry_after_seconds"] == 10
        assert (await client.complete({"model": "m"}, request_id="b"))["choices"] == [1]
