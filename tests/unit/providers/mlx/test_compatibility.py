"""Offline qualification fixtures for MLX-VLM compatibility profiles."""

import base64
import json

import httpx
import pytest

from cortexmux import CortexMux
from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import (
    InvalidRequestError,
    ProviderResponseError,
    StructuredOutputValidationError,
)
from cortexmux.providers.mlx import MLXClient
from cortexmux.providers.mlx.schemas import MAGISTRAL_R1
from cortexmux.schemas import StructuredVisionResponse

_MODEL = MAGISTRAL_R1.model
_REVISION = MAGISTRAL_R1.revision
_SELECTOR = "/synthetic/cache/snapshots/example"
_CONTROL = "Qwen3.8-27B-8bit"
_PNG = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII="
)
_SCHEMA = {
    "type": "object",
    "required": ["relation"],
    "properties": {"relation": {"const": "same_fact"}, "reason": {"type": "string"}},
}
_FACT = '{"relation":"same_fact","reason":"12 kg et 12 000 g représentent la même masse."}'
_GALLERY = '{"decision":"rejected","reason":"L\u2019image ne montre aucun robot."}'


def config(*, version="0.7.11", base_url="http://127.0.0.1:8080", check_openapi=False):
    return CortexMuxConfig.model_validate(
        {
            "providers": {
                "ollama": {"enabled": False},
                "comfyui": {"enabled": False},
                "mlx_vlm": {
                    "enabled": True,
                    "base_url": base_url,
                    "server_version": version,
                    "check_openapi_version": check_openapi,
                    "defaults": {"structured_output": _MODEL, "vision": _MODEL},
                    "compatibility_profiles": {
                        _MODEL: {
                            "profile": _REVISION,
                            "selector": _SELECTOR,
                            "reported_selectors": ["server-magistral"],
                        }
                    },
                },
            }
        }
    )


def reply(content, *, model=_SELECTOR, finish="stop", count=None, version=None):
    data = {
        "model": model,
        "choices": [
            {"message": {"role": "assistant", "content": content}, "finish_reason": finish}
        ],
    }
    if count is not None:
        data["usage"] = {"completion_tokens": count}
    if version is not None:
        data["server_version"] = version
    return httpx.Response(200, json=data)


@pytest.fixture
async def connect(monkeypatch):
    clients = []

    def build(handler, **settings):
        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        clients.append(client)
        monkeypatch.setattr(
            "cortexmux.facade.MLXClient",
            lambda url, **kwargs: MLXClient(url, client=client, **kwargs),
        )
        return CortexMux(config(**settings))

    yield build
    for client in clients:
        await client.aclose()


@pytest.mark.parametrize("suffix", ["", "/", "/v1", "/v1/"])
async def test_magistral_text_contract_and_private_audit(connect, suffix):
    raw = reply("  [THINK]Texte synthétique privé.[/THINK]\n" + _FACT, count=354)

    def handler(request):
        assert request.method == "POST"
        assert request.url.path == "/v1/chat/completions"
        payload = json.loads(request.content)
        assert payload["model"] == _SELECTOR
        assert payload["max_tokens"] == 354
        assert "response_format" not in payload
        assert "compatibility_profile" not in payload
        return raw

    async with connect(handler, base_url="http://127.0.0.1:8080" + suffix) as mux:
        response = await mux.astructured(
            "Compare 12 kg et 12 000 g.",
            provider="mlx_vlm",
            json_schema=_SCHEMA,
            max_tokens=354,
            compatibility_profile=_REVISION,
        )
    assert response.parsed == json.loads(_FACT)
    assert response.model == _MODEL
    audit = response.private_audit
    assert audit["response_body"] == raw.content
    assert audit["requested_model"] == _MODEL
    assert audit["reported_model"] == _SELECTOR
    assert audit["profile_revision"] == _REVISION
    assert audit["finish_reason"] == "stop"
    assert audit["usage"] == {"completion_tokens": 354}
    assert audit["duration_seconds"] >= 0
    assert _SELECTOR not in response.model_dump_json()
    assert "synthétique privé" not in repr(response)
    assert "synthétique privé" not in response.to_markdown()


@pytest.mark.parametrize("image_type", ["bytes", "path", "base64"])
async def test_gallery_sends_original_png_and_context(connect, tmp_path, image_type):
    original = base64.b64decode(_PNG)
    if image_type == "path":
        image = tmp_path / "original.png"
        image.write_bytes(original)
    elif image_type == "base64":
        image = _PNG
    else:
        image = original

    def handler(request):
        payload = json.loads(request.content)
        parts = payload["messages"][-1]["content"]
        assert parts == [
            {"type": "text", "text": "Galerie synthétique. Cherche un robot."},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{_PNG}"}},
        ]
        assert payload["model"] == _SELECTOR and payload["max_tokens"] == 300
        return reply(
            "[THINK]Texte synthétique.[/THINK]\n```json\n" + _GALLERY + "\n```",
            model="server-magistral",
            count=251,
            version="0.7.11",
        )

    async with connect(handler) as mux:
        response = await mux.avision(
            image,
            prompt="Galerie synthétique. Cherche un robot.",
            provider="mlx_vlm",
            json_schema={"type": "object", "required": ["decision", "reason"]},
            max_tokens=300,
        )
    assert isinstance(response, StructuredVisionResponse)
    assert response.parsed == json.loads(_GALLERY)


@pytest.mark.parametrize(
    "content",
    [
        '[THINK]incomplet {"relation":"same_fact"}',
        "[THINK]un[THINK]deux[/THINK][/THINK]" + _FACT,
        "[THINK]un[/THINK][THINK]deux[/THINK]" + _FACT,
        "[/THINK]" + _FACT,
        "parasite " + _FACT,
        _FACT + "\nparasite",
        _FACT + _FACT,
        "```json\n" + _FACT,
        "```json\n" + _FACT + "\n```\n```json\n{}\n```",
        '{"relation":"same_fact","relation":"same_fact"}',
        '{"relation":"same_fact","nested":{"x":1,"x":2}}',
        '{"relation":"same_fact","value":NaN}',
        '{"relation":"same_fact","value":1e999}',
        "[{}]",
        '{"relation":"different_fact"}',
    ],
)
async def test_qualified_parser_rejects_invalid_output(connect, content):
    async with connect(lambda _: reply(content)) as mux:
        with pytest.raises(StructuredOutputValidationError) as caught:
            await mux.astructured(
                "Compare", provider="mlx_vlm", json_schema=_SCHEMA, max_tokens=400
            )
    assert caught.value.private_audit["error"] == caught.value.to_dict()
    assert _SELECTOR not in repr(caught.value.to_dict())


async def test_preserves_reasoning_markers_inside_json_strings(connect):
    obj = {"relation": "same_fact", "reason": "[THINK] citation [/THINK]"}
    async with connect(lambda _: reply(json.dumps(obj))) as mux:
        response = await mux.astructured(
            "Compare", provider="mlx_vlm", json_schema=_SCHEMA, max_tokens=400
        )
    assert response.parsed == obj
    assert response.usage is None


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"finish": "length", "count": 1}, "truncated"),
        ({"count": 2}, "output token budget"),
        ({"count": True}, "token count is invalid"),
        ({"count": -1}, "token count is invalid"),
        ({"model": _CONTROL}, "unexpected model identity"),
        ({"model": None}, "unexpected model identity"),
        ({"version": "0.7.12"}, "server version mismatch"),
    ],
)
async def test_qualified_transport_checks_precede_json_parsing(connect, overrides, message):
    raw = reply(_FACT, **overrides)
    async with connect(lambda _: raw) as mux:
        with pytest.raises(ProviderResponseError, match=message) as caught:
            await mux.astructured("Compare", provider="mlx_vlm", max_tokens=1)
    assert caught.value.private_audit["response_body"] == raw.content


async def test_incompatible_explicit_profile_fails_before_io(connect):
    def handler(_request):
        pytest.fail("An incompatible profile must not perform I/O")

    async with connect(handler, version="0.7.12") as mux:
        with pytest.raises(InvalidRequestError, match="Incompatible"):
            await mux.astructured(
                "Compare", provider="mlx_vlm", max_tokens=400, compatibility_profile=_REVISION
            )


async def test_qwen_control_keeps_standard_validation(connect):
    def handler(request):
        assert json.loads(request.content)["model"] == _CONTROL
        return next(replies)

    replies = iter(
        [
            reply(_FACT, model=_CONTROL),
            reply("[THINK]synthetic[/THINK]" + _FACT, model=_CONTROL),
        ]
    )
    async with connect(handler) as mux:
        response = await mux.astructured("Compare", provider="mlx_vlm", model=_CONTROL)
        assert response.parsed == json.loads(_FACT)
        assert response.private_audit is None
        with pytest.raises(StructuredOutputValidationError):
            await mux.astructured("Compare", provider="mlx_vlm", model=_CONTROL)


async def test_wrong_server_version_uses_standard_validation_without_profile_request(connect):
    def handler(request):
        assert json.loads(request.content)["model"] == _MODEL
        return reply(_FACT, model=_MODEL)

    async with connect(handler, version="0.7.12") as mux:
        response = await mux.astructured("Compare", provider="mlx_vlm")
    assert response.private_audit is None


async def test_missing_budget_fails_before_io(connect):
    def handler(_request):
        pytest.fail("A qualified request requires an explicit budget")

    async with connect(handler) as mux:
        with pytest.raises(InvalidRequestError, match="max_tokens"):
            await mux.astructured("Compare", provider="mlx_vlm")


async def test_http_error_body_stays_in_private_audit(connect):
    async with connect(lambda _: httpx.Response(503, content=b"private server detail")) as mux:
        with pytest.raises(ProviderResponseError) as caught:
            await mux.astructured("Compare", provider="mlx_vlm", max_tokens=400)
    assert caught.value.private_audit["response_body"] == b"private server detail"
    assert "private server detail" not in repr(caught.value.to_dict())


@pytest.mark.parametrize("observed", ["0.7.11", "0.7.12", None])
async def test_openapi_metadata_is_checked_before_post(connect, observed):
    methods = []

    def handler(request):
        methods.append(request.method)
        if request.method == "POST":
            return reply(_FACT)
        assert request.url.path == "/openapi.json"
        if observed is None:
            return httpx.Response(404)
        return httpx.Response(
            200, json={"info": {"title": "MLX-VLM Inference API", "version": observed}}
        )

    async with connect(handler, check_openapi=True) as mux:
        if observed == "0.7.12":
            with pytest.raises(ProviderResponseError, match="server version mismatch"):
                await mux.astructured("Compare", provider="mlx_vlm", max_tokens=400)
            assert methods == ["GET"]
        else:
            response = await mux.astructured("Compare", provider="mlx_vlm", max_tokens=400)
            assert response.private_audit["openapi_version"] == observed
            assert methods == ["GET", "POST"]


async def test_invalid_image_fails_before_transport(connect):
    def handler(_request):
        pytest.fail("An invalid image must not perform I/O")

    async with connect(handler) as mux:
        with pytest.raises(InvalidRequestError, match="image format"):
            await mux.avision(b"not an image", prompt="Inspect", provider="mlx_vlm", max_tokens=40)
