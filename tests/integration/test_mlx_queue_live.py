"""Small opt-in structured qualification on an existing MLX queue."""

import asyncio
import os
from time import monotonic

import pytest

from cortexmux import CortexMux
from cortexmux.core.config import CortexMuxConfig
from cortexmux.queue import InferenceAttempt, SQLiteQueue

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("CORTEXMUX_LIVE_QUEUE_PROVIDER"),
        reason="Choose an enabled MLX provider in CORTEXMUX_LIVE_QUEUE_PROVIDER",
    ),
]


async def test_live_queue_structured() -> None:
    """Compare HTTP completion, local schema validation and synthetic expected values."""
    provider = os.environ["CORTEXMUX_LIVE_QUEUE_PROVIDER"]
    assert provider in ("mlx", "mlx_vlm", "mlx_lm")
    config = CortexMuxConfig.load()
    settings = getattr(config.providers, provider)
    assert settings.enabled and settings.coordinator and settings.coordinator.resource_group
    assert settings.defaults.structured_output
    queue = SQLiteQueue(settings.coordinator, "mlx")
    attempts: list[InferenceAttempt] = []

    async def record(attempt: InferenceAttempt) -> None:
        attempts.append(attempt)

    schema = {
        "type": "object",
        "properties": {"count": {"type": "integer"}},
        "required": ["count"],
        "additionalProperties": False,
    }

    default = settings.defaults.structured_output
    models = [default] * 4
    if os.getenv("CORTEXMUX_LIVE_QUEUE_MIX") == "1":
        models = [
            default,
            "Inkling-2-Mini-oQ4e-mtp",
            default,
            "gemma-4-31b-it-4bit",
            default,
            "Inkling-2-Mini-oQ4e-mtp",
            default,
        ]

    async def extract(mux: CortexMux, value: int, model: str) -> bool:
        result = await mux.astructured(
            f'Synthetic inventory: {value} books. Return only JSON with the integer field "count".',
            provider=provider,
            model=model,
            json_schema=schema,
            max_tokens=256,
            temperature=0,
            timeout=60,
        )
        return result.model == model and result.parsed == {"count": value}

    start = monotonic()
    async with CortexMux(config, before_inference_attempt=record) as mux:
        results = await asyncio.gather(
            *(extract(mux, 7 + 6 * i, m) for i, m in enumerate(models)), return_exceptions=True
        )
        if len(models) > 4 and all(r is True for r in results):
            results.append(await extract(mux, 55, default))
            models.append(default)
    ids = {a.queue_id for a in attempts}
    events = [e for e in (await asyncio.to_thread(queue.inspect))["events"] if e["id"] in ids]
    completed = sum(e["event"] == "inference_completed" for e in events)
    valid = sum(isinstance(result, bool) for result in results)
    correct = sum(result is True for result in results)
    errors = [type(result).__name__ for result in results if isinstance(result, BaseException)]
    print(
        f"attempts={len(attempts)} completed={completed} valid={valid} correct={correct} "
        f"errors={errors} elapsed_s={monotonic() - start:.3f}"
    )
    for model in dict.fromkeys(models):
        group = [r for m, r in zip(models, results, strict=True) if m == model]
        print(
            model,
            len(group),
            sum(r is True for r in group),
            [type(r).__name__ for r in group if r is not True],
        )
    print("switches", sum(e["event"] == "model_switch_requested" for e in events))
    assert completed == valid == correct == len(ids) == len(models)
    active = None
    for event in events:
        if event["event"] == "inference_started":
            assert active is None
            active = event["token"]
        elif event["event"] in ("inference_completed", "inference_failed"):
            assert active == event["token"]
            active = None
    assert active is None
