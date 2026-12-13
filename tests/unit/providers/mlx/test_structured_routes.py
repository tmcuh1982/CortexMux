"""Structured routing contracts at the HTTP boundary."""

import json

import httpx
import pytest
from pydantic import ValidationError

from cortexmux import CortexMux
from cortexmux.behavior import BehaviorBinding
from cortexmux.core.config import CortexMuxConfig, ModelProfile
from cortexmux.core.exceptions import (
    InvalidRequestError,
    ProviderResponseError,
    StructuredOutputValidationError,
    UnsupportedTaskError,
)
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.providers.mlx.provider import MLXProvider
from cortexmux.providers.ollama.client import OllamaClient
from cortexmux.providers.ollama.provider import OllamaProvider
from cortexmux.queue import QueueConfig
from cortexmux.schemas.requests import StructuredOutputRequest

MODEL = "gemma-4-31b-it-4bit"
SCHEMA = {
    "type": "object",
    "properties": {"answer": {"const": "ok"}},
    "required": ["answer"],
    "additionalProperties": False,
}
FORMAT = {
    "type": "json_schema",
    "json_schema": {"name": "cortexmux_output", "strict": True, "schema": SCHEMA},
}


def configured_mux(*, strict_instance=False, handler, coordinator=None):
    identity = {"server": "omlx", "server_version": "test-version", "model": MODEL}
    mlx_route = {"provider": "omlx", "model": MODEL, "options": {"max_tokens": 512}}
    ollama_route = {"provider": "ollama", "model": "ollama-model"}
    routes = {
        "think-on": {**mlx_route, "think": True, "strict_json_schema": True},
        "think-off": {**mlx_route, "think": False, "strict_json_schema": True},
        "think-default": {**mlx_route, "strict_json_schema": True},
        "plain": {**mlx_route, "strict_json_schema": False},
        "unbound": {**mlx_route, "model": "unbound", "strict_json_schema": True},
        "ollama-plain": {**ollama_route, "think": False},
        "ollama-strict": {**ollama_route, "strict_json_schema": True},
    }
    config = CortexMuxConfig.model_validate(
        {
            "providers": {"ollama": {"enabled": False}, "comfyui": {"enabled": False}},
            "routing": {
                "validate_model_availability": False,
                "profiles": {key: {"structured_output": route} for key, route in routes.items()},
            },
        }
    )
    mux = CortexMux(config)
    client = httpx.AsyncClient(
        base_url="http://127.0.0.1:11434", transport=httpx.MockTransport(handler)
    )
    mux.register_provider(
        MLXProvider(
            MLXClient("http://127.0.0.1:8000", client=client, coordinator=coordinator),
            name="omlx",
            server_version=identity["server_version"],
            strict_json_schema=strict_instance,
            behavior_profiles={
                MODEL: BehaviorBinding.model_validate(
                    {
                        "identity": identity,
                        "qualification_policy": "offline",
                        "profile": {
                            "profile_id": "test-omlx",
                            "revision": 1,
                            "provider": "omlx",
                            "identity": identity,
                            "rules": {
                                "reasoning": "omlx",
                                "omlx_configurable_think": True,
                                "json_fence": True,
                            },
                            "fixtures": [{"raw": '{"answer":"ok"}', "accepted": True}],
                        },
                    }
                )
            },
        )
    )
    return mux, client


def reply(*, content='{"answer":"ok"}', finish="stop", headers=None, reasoning=None):
    return httpx.Response(
        200,
        headers=headers,
        json={
            "model": MODEL,
            "choices": [
                {
                    "finish_reason": finish,
                    "message": {
                        "role": "assistant",
                        "content": content,
                        "reasoning_content": reasoning,
                    },
                }
            ],
        },
    )


async def test_profile_resolution_and_isolation_at_http_boundary():
    payloads = []

    def handler(request):
        assert request.url.path == "/v1/chat/completions"
        payload = json.loads(request.content)
        payloads.append(payload)
        enabled = payload.get("chat_template_kwargs", {}).get("enable_thinking")
        return reply(reasoning="synthetic reasoning" if enabled else None)

    mux, client = configured_mux(handler=handler)
    async with client, mux:
        for profile, override, enabled, strict in [
            ("think-on", None, True, True),
            ("think-off", None, False, True),
            ("think-default", None, None, True),
            ("think-on", False, False, True),
            ("think-off", True, True, True),
            ("plain", None, None, False),
        ]:
            response = await mux.astructured(
                "task",
                model_profile=profile,
                json_schema=SCHEMA,
                think=override,
                strict_json_schema=False,
            )
            payload = payloads[-1]
            assert payload["model"] == MODEL
            assert "enable_thinking" not in payload
            if enabled is None:
                assert "chat_template_kwargs" not in payload
            else:
                assert payload["chat_template_kwargs"] == {"enable_thinking": enabled}
            assert payload.get("response_format") == (FORMAT if strict else None)
            assert response.parsed == {"answer": "ok"}
            assert response.raw_metadata["behavior"]["reasoning_present"] is (enabled is True)
            assert "synthetic reasoning" not in response.model_dump_json()
            assert response.routing.selected_provider == "omlx"
            assert response.routing.selected_model == MODEL
            assert response.routing.request_id == response.request_id
        assert len(payloads) == 6

        mux.config.routing.active_profile = "think-on"
        await mux.astructured("task", json_schema=SCHEMA)
        assert payloads[-1]["response_format"] == FORMAT
        # Either explicit selector bypasses the route policy, even for the same model.
        mux.config.providers.omlx.defaults.structured_output = MODEL
        for target in ({"provider": "omlx"}, {"model": MODEL}):
            await mux.astructured(
                "task", model_profile="think-on", max_tokens=512, json_schema=SCHEMA, **target
            )
            assert "response_format" not in payloads[-1]
            assert "chat_template_kwargs" not in payloads[-1]


@pytest.mark.parametrize(
    ("content", "finish", "warning", "error", "category"),
    [
        (
            '{"answer":"ok"}',
            "stop",
            '199 omlx "response_format strict json_schema not enforced"',
            ProviderResponseError,
            "transport",
        ),
        (
            '{"answer":"ok"}',
            "stop",
            '199 omlx "response_format not enforced"',
            ProviderResponseError,
            "transport",
        ),
        ('{"answer":"ok"}', "length", False, ProviderResponseError, "truncation"),
        ('{"answer":', "stop", False, StructuredOutputValidationError, "syntax"),
        ('{"answer":"wrong"}', "stop", False, StructuredOutputValidationError, "schema"),
        ('```json\n{"answer":"ok"}\n```', "stop", False, StructuredOutputValidationError, "syntax"),
    ],
)
async def test_strict_failures_preserve_route_without_retry(
    content, finish, warning, error, category
):
    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        headers = {"Warning": warning} if warning else None
        return reply(content=content, finish=finish, headers=headers)

    mux, client = configured_mux(handler=handler)
    async with client, mux:
        request = StructuredOutputRequest(
            prompt="task", json_schema=SCHEMA, model_profile="think-default", request_id="audit-id"
        )
        with pytest.raises(error) as caught:
            await mux.arun(request)
    assert len(calls) == 1
    assert calls[0]["response_format"] == FORMAT
    context = caught.value.context
    assert context["provider"] == "omlx"
    assert context["model"] == MODEL
    assert context["model_profile"] == "think-default"
    assert context["request_id"] == "audit-id"
    assert context["behavior"]["category"] == category


async def test_incompatible_routes_and_missing_schema_fail_before_inference():
    payloads = []

    def handler(request):
        assert request.url.path == "/api/generate"
        payloads.append(json.loads(request.content))
        return httpx.Response(200, json={"response": '{"answer":"ok"}'})

    mux, client = configured_mux(handler=handler)
    mux.register_provider(
        OllamaProvider(OllamaClient("http://127.0.0.1:11434", timeout=10, client=client))
    )
    async with client, mux:
        for profile, provider, model in [
            ("unbound", "omlx", "unbound"),
            ("ollama-strict", "ollama", "ollama-model"),
        ]:
            with pytest.raises(UnsupportedTaskError) as caught:
                await mux.astructured("task", model_profile=profile, json_schema=SCHEMA)
            assert caught.value.context["model_profile"] == profile
            assert caught.value.context["provider"] == provider
            assert caught.value.context["model"] == model
            assert caught.value.context["request_id"]
        with pytest.raises(InvalidRequestError, match="requires a JSON Schema"):
            await mux.astructured("task", model_profile="think-off")
        with pytest.raises(UnsupportedTaskError):
            async for _ in mux.astream_structured(
                "task", model_profile="ollama-strict", json_schema=SCHEMA
            ):
                pytest.fail("A strict stream must fail before emitting an event")
        assert not payloads
        response = await mux.astructured("task", model_profile="ollama-plain", json_schema=SCHEMA)
        assert response.parsed == {"answer": "ok"}
        assert len(payloads) == 1
        assert payloads[0]["think"] is False
        assert payloads[0]["format"] == SCHEMA


def test_sync_and_instance_strictness():
    payloads = []

    def handler(request):
        payloads.append(json.loads(request.content))
        return reply()

    for strict_instance in (False, True):
        mux, client = configured_mux(strict_instance=strict_instance, handler=handler)
        with mux:
            try:
                response = mux.structured("task", model_profile="think-off", json_schema=SCHEMA)
                assert response.parsed == {"answer": "ok"}
                assert payloads[-1]["response_format"] == FORMAT
                assert payloads[-1]["chat_template_kwargs"] == {"enable_thinking": False}
                mux.structured(
                    "task", provider="omlx", model=MODEL, max_tokens=512, json_schema=SCHEMA
                )
                assert payloads[-1].get("response_format") == (FORMAT if strict_instance else None)
                mux.structured(
                    "task", model_profile="plain", json_schema=SCHEMA, strict_json_schema=True
                )
                assert payloads[-1]["response_format"] == FORMAT
                if strict_instance:
                    mux.structured("task", model_profile="plain", json_schema=SCHEMA)
                    assert payloads[-1]["response_format"] == FORMAT
                    with pytest.raises(
                        UnsupportedTaskError, match="does not support this task/model"
                    ):
                        mux.structured("task", provider="omlx", model="unbound", json_schema=SCHEMA)
            finally:
                mux._sync(client.aclose())


@pytest.mark.parametrize("setting", [{"think": "false"}, {"strict_json_schema": "true"}])
def test_route_settings_are_booleans(setting):
    with pytest.raises(ValidationError):
        ModelProfile.model_validate(
            {"structured_output": {"provider": "omlx", "model": MODEL, **setting}}
        )


@pytest.mark.parametrize(
    "status,body",
    [
        (507, {"detail": "Cannot load I: projected memory would exceed dynamic memory ceiling"}),
        (400, {"error": {"code": "prefill_memory_exceeded", "type": "invalid_request_error"}}),
        (200, {"error": {"omlx_code": "prefill_memory_exceeded"}}),
    ],
)
async def test_coordinated_profile_replays_exact_request(tmp_path, status, body):
    payloads = []

    def handler(request):
        payloads.append(request.content)
        if len(payloads) == 1:
            return httpx.Response(status, json=body)
        return reply(reasoning="synthetic reasoning")

    config = QueueConfig(path=tmp_path / "q", delays=(0.01,), jitter=0)
    mux, client = configured_mux(handler=handler, coordinator=config)
    async with client, mux:
        response = await mux.astructured("task", model_profile="think-on", json_schema=SCHEMA)
    assert response.parsed == {"answer": "ok"}
    assert len(payloads) == 2 and payloads[0] == payloads[1]
    payload = json.loads(payloads[0])
    assert payload["stream"] is False
    assert payload["chat_template_kwargs"] == {"enable_thinking": True}
    assert payload["response_format"] == FORMAT


@pytest.mark.parametrize("code", ["code", "omlx_code"])
async def test_aborted_prefill_is_not_replayed(tmp_path, code):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, json={"error": {code: "prefill_memory_aborted"}})

    mux, client = configured_mux(
        handler=handler, coordinator=QueueConfig(path=tmp_path / "q", delays=(0.01,))
    )
    async with client, mux:
        with pytest.raises(ProviderResponseError, match="interruption"):
            await mux.astructured("task", model_profile="think-on", json_schema=SCHEMA)
    assert len(calls) == 1


@pytest.mark.parametrize(
    "enabled,content,accepted",
    [
        (True, '```json\n{"answer":"ok"}\n```', True),
        (False, '```json\n{"answer":"ok"}\n```', False),
        (True, '```json\n{"answer":"wrong"}\n```', False),
        (True, '```json\n{"answer":"ok","answer":"ok"}\n```', False),
        (True, '```json\n{"answer":"ok"}\n``` trailing', False),
    ],
)
async def test_explicit_json_fence(enabled, content, accepted):
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda r: reply(content=content))
    ) as client:
        provider = MLXProvider(
            MLXClient("http://localhost", client=client),
            json_fence_models=(MODEL,) if enabled else (),
        )
        request = StructuredOutputRequest(model=MODEL, prompt="synthetic", json_schema=SCHEMA)
        if accepted:
            response = await provider.execute(request)
            assert response.parsed == {"answer": "ok"}
            assert response.raw_metadata["transformations"] == ["json_fence"]
        else:
            with pytest.raises(StructuredOutputValidationError):
                await provider.execute(request)
