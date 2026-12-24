"""Gateway tests use the in-process ASGI adapter and mock provider HTTP."""

import asyncio
import json
from pathlib import Path

import httpx
import pytest

from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import ConfigurationError
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.server import create_app

AUTH = {"Authorization": "Bearer " + "t" * 40}


@pytest.fixture
async def gateway(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    config = CortexMuxConfig.load(path="configs/server.example.toml", environ={})
    config.providers.mlx_vlm.coordinator = config.providers.mlx_vlm.coordinator.model_copy(
        update={"path": tmp_path / "q", "delays": (0.01,)}
    )
    from cortexmux.core.config import ServerModel

    config.server.models["decision"] = ServerModel(
        provider="mlx_vlm", model="test-decision", kind="systemone"
    )
    config.server.models["qwen"] = config.server.models["qwen"].model_copy(
        update={"capture_private": True}
    )
    seen = []
    active = 0

    async def handler(request):
        nonlocal active
        assert active == 0
        active += 1
        await asyncio.sleep(0.01)
        active -= 1
        body = json.loads(request.content)
        seen.append(body)
        assert "authorization" not in request.headers
        if "input" in body:
            return httpx.Response(
                200, json={"model": body["model"], "data": [{"index": 0, "embedding": [0.5, 0.2]}]}
            )
        if "questions" in body:
            return httpx.Response(
                200, json={"model": body["model"], "answers": {"q": {"type": "noul", "noul": 0.8}}}
            )
        prompt = body["messages"][-1]["content"]
        if prompt == "retry" and len(seen) == 1:
            return httpx.Response(507, json={"error": {"type": "InsufficientMemoryError"}})
        if prompt == "error":
            return httpx.Response(400, json={"detail": "private-detail"})
        return httpx.Response(
            200,
            json={
                "model": None if prompt == "wrong" else body["model"],
                "usage": {
                    "input_tokens": 11,
                    "prompt_tokens": 11,
                    "completion_tokens": 3,
                    "output_tokens": 3,
                    "completion_tokens_details": {
                        "reasoning_tokens": None if prompt == "missing" else 0
                    },
                },
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "role": "assistant",
                            "reasoning_content": "private-test" if prompt == "reason" else "",
                            "content": '{"n":2}',
                        },
                    }
                ],
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as upstream:
        monkeypatch.setattr(
            "cortexmux.facade.MLXClient", lambda url, **kw: MLXClient(url, client=upstream, **kw)
        )
        monkeypatch.delenv("MLX_API_KEY", raising=False)
        app = create_app(config, token="t" * 40, traffic_path=tmp_path / "calls.sqlite3")
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client,
        ):
            yield client, seen


async def test_auth_and_limits(gateway):
    c, seen = gateway
    assert (await c.get("/health")).status_code == 401
    assert (await c.get("/v1/models", headers={"Authorization": "Bearer no"})).status_code == 401
    c.headers.update(AUTH)
    assert (await c.get("/health")).json()["pending"] == 0
    assert [r["id"] for r in (await c.get("/v1/models")).json()["data"]] == [
        "qwen",
        "inkling",
        "gemma",
        "embedding",
        "decision",
    ]
    for change, status in [
        ({"model": "other"}, 404),
        ({"stream": True}, 400),
        ({"tools": []}, 400),
        ({"provider": "codex"}, 400),
        ({"max_tokens": 5000}, 400),
        ({"prompt": "a" * 1050000}, 413),
    ]:
        r = await c.post("/v1/completions", json={"model": "qwen", "prompt": "hi", **change})
        assert r.status_code == status
    assert not seen


async def test_shared_queue(gateway):
    c, seen = gateway
    c.headers.update(AUTH)
    a, b, d = await asyncio.gather(
        c.post(
            "/v1/chat/completions",
            json={"model": "qwen", "messages": [{"role": "user", "content": "a"}]},
        ),
        c.post("/v1/completions", json={"model": "inkling", "prompt": "b"}),
        c.post(
            "/v1/structured",
            json={
                "model": "gemma",
                "prompt": "c",
                "json_schema": {"type": "object", "required": ["n"]},
            },
        ),
    )
    assert a.json()["choices"][0]["message"]["content"] == '{"n":2}'
    assert b.json()["choices"][0]["text"] == '{"n":2}'
    assert d.json()["parsed"] == {"n": 2}
    assert len(seen) == 3
    assert all(
        "raw_metadata" not in r.text and r.json()["audit"]["identity_verified"] for r in (a, b, d)
    )
    bad = await c.post("/v1/completions", json={"model": "qwen", "prompt": "error"})
    assert bad.status_code == 502 and "private-detail" not in bad.text


def test_requires_models_and_token():
    with pytest.raises(ConfigurationError):
        create_app(CortexMuxConfig(), token="weak")
    with pytest.raises(ConfigurationError):
        create_app(CortexMuxConfig(), token="x" * 40)


async def test_profile_receipts(gateway):
    c, seen = gateway
    c.headers.update(AUTH)
    info = (await c.get("/v1/models")).json()["data"][0]
    body = {
        "model": "qwen",
        "prompt": "reason",
        "json_schema": {"type": "object"},
        "think": True,
        "strict_json_schema": True,
        "correlation_id": "test-call-01",
    }
    path = "/v1/structured"
    assert (await c.post(path, json={**body, "binding_id": "bad"})).status_code == 409
    assert not seen
    response = await c.post(
        path, json={**body, "binding_id": info["binding_id"], "capture_private": True}
    )
    assert response.json()["private"]["message"]["reasoning_content"] == "private-test"
    audit = response.json()["audit"]
    assert audit["behavior"]["fingerprint"] == info["structured_profile"]["fingerprint"]
    assert audit["attempts"][0]["status_code"] == 200
    assert seen[-1]["chat_template_kwargs"] == {"enable_thinking": True}
    assert seen[-1]["response_format"]["json_schema"]["strict"]
    status = await c.get("/v1/requests/test-call-01")
    assert status.json()["audit"] == audit and "private-test" not in status.text
    assert (await c.post(path, json=body)).status_code == 409
    body.pop("correlation_id")
    assert "private-test" not in (await c.post(path, json=body)).text
    body.update(model="inkling", prompt="zero", think=False)
    assert (await c.post(path, json=body)).status_code == 200
    assert seen[-1]["chat_template_kwargs"] == {"reasoning_effort": "none"}
    assert seen[-1]["thinking_budget"] == 0
    for prompt in ("reason", "missing", "wrong"):
        failure = await c.post(path, json={**body, "prompt": prompt})
        assert failure.status_code == 502 and "private-test" not in failure.text
        assert failure.json()["audit"]["attempts"][0]["number"] == 1
    assert failure.json()["error"]["type"] == "identity_mismatch"


async def test_specialized_routes(gateway):
    c, seen = gateway
    c.headers.update(AUTH)
    assert (await c.post("/v1/embeddings", json={"model": "qwen", "input": "a"})).status_code == 400
    assert not seen
    emb = await c.post("/v1/embeddings", json={"model": "embedding", "input": "a"})
    assert emb.json()["data"][0]["embedding"] == [0.5, 0.2]
    assert (
        await c.post("/v1/embeddings", json={"model": "embedding", "input": ["a", "b"]})
    ).status_code == 502
    dec = await c.post(
        "/v1/systemone",
        json={
            "model": "decision",
            "state": "test",
            "questions": {"q": {"type": "noul", "instructions": "test?"}},
        },
    )
    assert dec.json()["answers"]["q"]["noul"] == 0.8
    for image, status in [
        ("/etc/passwd", 400),
        (
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
            200,
        ),
    ]:
        response = await c.post(
            "/v1/vision", json={"model": "inkling", "prompt": "test", "image_base64": image}
        )
        assert response.status_code == status, response.text
    assert "base64" not in response.text


async def test_schema_bounds_and_unsupported_think(gateway):
    c, seen = gateway
    c.headers.update(AUTH)
    ref = {"$ref": "#/$defs/N"}
    schema = {"type": "object", "properties": {"n": ref}, "$defs": {"N": {"type": "integer"}}}
    body = {"model": "gemma", "prompt": "test", "json_schema": schema, "strict_json_schema": True}
    path = "/v1/structured"
    assert (await c.post(path, json={**body, "think": True})).status_code == 400
    for bad in [{"$ref": "https://example.org"}, {**schema, "$defs": {"N": ref}}]:
        assert (await c.post(path, json={**body, "json_schema": bad})).status_code == 400
    assert not seen
    assert (await c.post(path, json=body)).status_code == 200
    assert seen[-1]["response_format"]["json_schema"]["schema"]["properties"]["n"] == {
        "type": "integer"
    }
    assert (await c.post(path, json={**body, "model": "qwen", "think": True})).json()["error"][
        "type"
    ] == "reasoning_unconfirmed"


async def test_attempt_receipt_retains_pre_generation_refusal(gateway):
    c, seen = gateway
    c.headers.update(AUTH)
    response = await c.post("/v1/completions", json={"model": "qwen", "prompt": "retry"})
    attempts = response.json()["audit"]["attempts"]
    assert len(seen) == 2
    assert [a["status_code"] for a in attempts] == [507, 200]
    assert attempts[0]["queue_id"] == attempts[1]["queue_id"]
    assert attempts[0]["attempt_id"] != attempts[1]["attempt_id"]
    assert attempts[0]["error"] == "ProviderInsufficientMemoryError"


async def test_recover_structured_response_without_replaying(gateway):
    c, seen = gateway
    c.headers.update(AUTH)
    key = {"x-cortexmux-recovery": "a" * 64}
    for private in (False, True):
        cid = f"recovery-test-{private}"
        body = {
            "model": "qwen",
            "prompt": "reason",
            "json_schema": {"type": "object"},
            "correlation_id": cid,
            "capture_private": private,
        }
        response = await c.post("/v1/structured", json=body, headers=key)
        assert response.status_code == 200
        path = "/v1/requests/" + cid
        assert set((await c.get(path)).json()) == {"audit"}
        wrong = await c.get(path, headers={"x-cortexmux-recovery": "b" * 64})
        assert set(wrong.json()) == {"audit"}
        recovered = await c.get(path, headers=key)
        if private:
            assert set(recovered.json()) == {"audit"}
        else:
            assert recovered.content == response.content
            assert recovered.headers["cache-control"] == "no-store"
    assert len(seen) == 2


async def test_cm09_receipt(gateway, tmp_path: Path):
    import time

    from tools.monitor.app import _traffic

    c, _ = gateway
    c.headers.update(AUTH)

    async def send(agent):
        r = await c.post(
            "/v1/chat/completions",
            headers={"X-CortexMux-App": "sample-app", "X-CortexMux-Agent": agent},
            json={"model": "qwen", "messages": [{"role": "user", "content": "private-synthetic"}]},
        )
        assert r.status_code == 200
        return r.json()["audit"]["attempts"][0]["queue_id"]

    keys = await asyncio.gather(send("worker-a"), send("worker-b"))
    for _ in range(100):
        db = _traffic(tmp_path / "calls.sqlite3", time.time())
        if len(db) == 2 and all(r["terminal"] == "success" for r in db.values()):
            break
        await asyncio.sleep(0.01)
    assert [db[k]["agent"] for k in keys] == ["worker-a", "worker-b"]
    for row in db.values():
        assert row["incoming"] == 11 and row["outgoing"] == 3
        assert row["api"] == "/v1/chat/completions" and row["app"] == "sample-app"
    assert "private-synthetic" not in repr(db)
