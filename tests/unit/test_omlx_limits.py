"""Dynamic oMLX limits without live network access."""

import json
from pathlib import Path

import httpx
import pytest

from cortexmux.core.config import CortexMuxConfig
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.server import create_app
from cortexmux.server_contracts import describe


@pytest.mark.parametrize("policy", [None, 2000])
async def test_live_limits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, policy: int | None):
    config = CortexMuxConfig.load(path="configs/server.example.toml", environ={})
    old = describe(config, "qwen")
    target = config.server.models["qwen"]
    config.server.models["qwen"] = target.model_copy(
        update={"omlx_limits": True, "max_tokens": policy, "legacy_max_tokens": old["max_tokens"]}
    )
    config.server.text_body_bytes = 8 * 1024**2
    config.server.chat_messages = 4096
    settings = config.providers.mlx_vlm
    settings.coordinator = settings.coordinator.model_copy(update={"path": tmp_path / "queue"})
    seen = []
    gets = []
    clients = []
    rows = [
        dict(
            id=target.model, max_context_window=1048576, max_tokens=16384, model_path="private-path"
        )
    ]

    def handler(request):
        if request.method == "GET":
            gets.append(request.url.path)
            return httpx.Response(200, json={"models": rows})
        body = json.loads(request.content)
        seen.append(body)
        return httpx.Response(
            200,
            json={
                "model": target.model,
                "choices": [
                    {"finish_reason": "stop", "message": {"role": "assistant", "content": "ok"}}
                ],
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as upstream:

        def make(url, **kwargs):
            client = MLXClient(url, client=upstream, **kwargs)
            clients.append(client)
            return client

        monkeypatch.setattr("cortexmux.facade.MLXClient", make)
        app = create_app(config, token="x" * 40)
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app),
                base_url="http://localhost",
                headers={"Authorization": "Bearer " + "x" * 40},
            ) as c,
        ):
            catalog = await c.get("/v1/models")
            assert "private-path" not in catalog.text and catalog.json()["data"][0] == old
            cap = catalog.json()["capabilities"]["qwen"]
            assert cap["max_context_window"] == 1048576 and cap["default_max_tokens"] == (
                policy or 16384
            )
            path = "/v1/chat/completions"
            body = dict(
                model="qwen",
                binding_id=old["binding_id"],
                messages=[dict(role="user", content="a" * 1100000)],
            )
            result = await c.post(path, json=body)
            assert result.status_code == 200, result.text
            assert seen[-1]["max_tokens"] == (policy or 16384)
            body["messages"] = [dict(role="user", content="test")] * 130
            result = await c.post(path, json={**body, "max_tokens": 100000})
            assert result.status_code == (400 if policy else 200)
            if not policy:
                assert seen[-1]["max_tokens"] == 100000
            assert gets == ["/v1/models/status"]
            rows[0]["max_tokens"] = 1200
            clients[0]._limits_until = 0
            assert (await c.post(path, json=body)).status_code == 200
            assert seen[-1]["max_tokens"] == 1200
            count = len(seen)
            rows.append(rows[0])
            clients[0]._limits_until = 0
            assert (await c.post(path, json=body)).status_code == 503
            assert len(seen) == count


@pytest.mark.parametrize("bad", [True, 0, -1, None, "4096"])
async def test_invalid_limits(bad):
    def handler(request):
        return httpx.Response(
            200, json={"models": [dict(id="qwen", max_tokens=bad, max_context_window=128)]}
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as upstream:
        client = MLXClient("http://localhost", client=upstream)
        assert await client.model_limits("qwen") is None
