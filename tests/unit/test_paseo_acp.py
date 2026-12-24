"""Offline checks for the optional Paseo bridge."""

import asyncio
import json
from typing import Any

import httpx
import pytest

from tools.paseo_acp import Bridge


@pytest.mark.parametrize("case", ["success", "cancel", "timeout", "redirect", "invalid"])
def test_bridge(case: str, capsys: pytest.CaptureFixture[str]) -> None:
    async def run() -> None:
        calls = []

        async def handler(req: httpx.Request) -> httpx.Response:
            if req.method == "GET":
                assert str(req.url) == "http://127.0.0.1:18787/v1/models"
                return httpx.Response(
                    200,
                    json={
                        "data": [
                            {
                                "provider": "mlx_vlm",
                                "id": name,
                                "physical_model": name.upper(),
                                "binding_id": "binding-" + name,
                                "operations": [op],
                            }
                            for name, op in [
                                ("qwen", "chat"),
                                ("nano", "chat"),
                                ("embedding", "embeddings"),
                            ]
                        ]
                    },
                )
            assert str(req.url) == "http://127.0.0.1:18787/v1/chat/completions"
            assert req.headers["x-cortexmux-app"] == "paseo-local"
            calls.append(json.loads(req.content))
            if case == "cancel":
                await asyncio.Event().wait()
            if case == "timeout":
                raise httpx.ReadTimeout("secret")
            if case == "redirect":
                return httpx.Response(307, headers={"Location": "https://example.org"})
            return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            b = Bridge(client)

            async def send(method: str, **params: Any) -> None:
                await b.handle({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})

            await send("initialize", protocolVersion=1)
            await send("session/new")
            result = json.loads(capsys.readouterr().out.splitlines()[-1])["result"]
            assert [x["modelId"] for x in result["models"]["availableModels"]] == ["qwen", "nano"]
            await send("session/set_model", sessionId="foreign", modelId="nano")
            await send("session/set_model", sessionId=b.session, modelId="embedding")
            assert b.model == "qwen"
            msg = [{"type": "text", "text": "secret"}]
            await send("session/prompt", sessionId="foreign", prompt=msg)
            await send("session/prompt", sessionId=b.session, prompt=[{"type": "image"}])
            assert not calls
            if case == "invalid":
                return
            await send("session/prompt", sessionId=b.session, prompt=msg)
            if case == "cancel":
                await send("session/prompt", sessionId=b.session, prompt=msg)
                await send("session/set_model", sessionId=b.session, modelId="nano")
                assert b.model == "qwen"
                await b.handle({"method": "session/cancel", "params": {"sessionId": b.session}})
            assert b.pending
            await b.pending
            assert len(calls) == 1 and calls[0]["model"] == "qwen"
            out = capsys.readouterr().out
            assert "secret" not in out
            if case == "success":
                await send("session/set_model", sessionId=b.session, modelId="nano")
                assert "agent_message_chunk" in out and "end_turn" in out
                await send("session/prompt", sessionId=b.session, prompt=msg)
                assert len(calls[1]["messages"]) == 3
                await send("session/new")
                assert calls[1]["model"] == "nano" and calls[1]["binding_id"] == "binding-nano"
                assert not b.history and b.model == "qwen"
            else:
                assert not b.history
                assert ("cancelled" if case == "cancel" else "Aucun renvoi") in out

    asyncio.run(run())
