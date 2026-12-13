"""Offline native oMLX decision discovery and routing tests."""

import json

import httpx
import pytest

from cortexmux import CortexMux
from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import RemoteHostNotAllowedError
from cortexmux.providers.typesafe import TypeSafeProvider
from cortexmux.providers.typesafe.omlx import OmlxDecisionClient
from cortexmux.schemas.decisions import NoulAnswer, NoulQuestion


def test_native_transport_requires_approved_mlx_host() -> None:
    config = CortexMuxConfig.model_validate(
        {
            "providers": {
                "typesafe": {"enabled": True, "use_omlx": True},
                "mlx": {"base_url": "https://192.0.2.1/v1"},
            }
        }
    )
    with pytest.raises(RemoteHostNotAllowedError):
        CortexMux(config)


@pytest.mark.asyncio
async def test_native_decision_uses_studio_catalog_and_systemone() -> None:
    paths = []

    def handle(request: httpx.Request) -> httpx.Response:
        paths.append(request.url.path)
        assert request.headers["Authorization"] == "Bearer studio-key"
        if request.method == "GET":
            return httpx.Response(
                200,
                json={
                    "data": [
                        {"id": "jev", "model_type": "decision"},
                        {"id": "chat", "model_type": "llm"},
                    ]
                },
            )
        assert json.loads(request.content)["questions"]["ok"]["type"] == "noul"
        return httpx.Response(
            200, json={"model": "jev", "answers": {"ok": {"type": "noul", "noul": 0.125}}}
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as transport:
        provider = TypeSafeProvider(
            OmlxDecisionClient(
                "https://studio.test:8081/v1",
                api_key="studio-key",
                provider_name="typesafe",
                client=transport,
            )
        )
        assert [m.name for m in await provider.list_models()] == ["jev"]
        config = CortexMuxConfig.model_validate(
            {"providers": {"typesafe": {"default_model": "jev"}}}
        )
        async with CortexMux(config, register_builtin_providers=False) as mux:
            mux.register_provider(provider)
            result = await mux.adecide("sample", {"ok": NoulQuestion(instructions="OK?")})
        assert result.answers["ok"] == NoulAnswer(type="noul", noul=0.125)
        assert paths[-1] == "/v1/systemone"
        assert set(paths) == {"/v1/models", "/v1/systemone"}
