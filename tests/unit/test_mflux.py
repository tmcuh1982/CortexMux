"""Contract checks without a GPU, a live service or external network access."""

import asyncio
import base64
import hashlib
import json
from pathlib import Path

import httpx
import pytest
from typer.testing import CliRunner

from cortexmux.cli import remote
from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import ConfigurationError
from cortexmux.providers import mflux
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.server import create_app

PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
BODY = {"model": mflux.MODEL, "prompt": "private prompt", "seed": 412}
GEN = "/v1/images/generations"
EDIT = "/v1/images/edits"


def test_missing_snapshot(tmp_path):
    with pytest.raises(ConfigurationError):
        mflux.validate_runtime(tmp_path)


async def test_image_api_and_shared_admission(tmp_path, monkeypatch):
    cfg = CortexMuxConfig.load(path="configs/server.example.toml", environ={})
    cfg.server.mflux_root = tmp_path
    cfg.providers.mlx_vlm.coordinator = cfg.providers.mlx_vlm.coordinator.model_copy(
        update={"path": tmp_path / "test.sqlite"}
    )
    monkeypatch.setattr(mflux, "validate_runtime", lambda root: None)
    started = asyncio.Event()
    release = asyncio.Event()
    sequence = []

    async def render(root, options, reference):
        sequence.append("edit" if reference else "generate")
        started.set()
        await release.wait()
        sequence.append("finished")
        return base64.b64decode(PNG)

    monkeypatch.setattr(mflux, "_render", render)

    def handler(request):
        sequence.append("text")
        return httpx.Response(
            200,
            json={
                "model": json.loads(request.content)["model"],
                "choices": [
                    {"finish_reason": "stop", "message": {"role": "assistant", "content": "ok"}}
                ],
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as upstream:
        monkeypatch.setattr(
            "cortexmux.facade.MLXClient", lambda url, **kw: MLXClient(url, client=upstream, **kw)
        )
        app = create_app(cfg, token="z" * 40)
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client,
        ):
            assert (await client.post(GEN, json=BODY)).status_code == 401
            client.headers["Authorization"] = "Bearer " + "z" * 40
            item = (await client.get("/v1/models")).json()["data"][-1]
            assert item["provider"] == "mflux"
            for path, fields in [
                (GEN, {"size": "4000x4000"}),
                (GEN, {"steps": 61}),
                (GEN, {"model": "qwen"}),
                (EDIT, {}),
                (EDIT, {"image_base64": "YWJj"}),
                (GEN, {"image_base64": PNG}),
                (GEN, {"url": "file:///tmp/x"}),
            ]:
                assert (await client.post(path, json={**BODY, **fields})).status_code == 400
            assert (await client.post(GEN, json={**BODY, "binding_id": "bad"})).status_code == 409
            assert not sequence
            task = asyncio.create_task(
                client.post(GEN, json={**BODY, "binding_id": item["binding_id"]})
            )
            await asyncio.wait_for(started.wait(), timeout=3)
            text = asyncio.create_task(
                client.post("/v1/completions", json={"model": "qwen", "prompt": "ok"})
            )
            await asyncio.sleep(0.1)
            assert not text.done()
            release.set()
            result = (await task).json()
            assert (await text).status_code == 200
            assert result["data"][0]["b64_json"] == PNG
            audit = result["audit"]
            assert (
                audit["attempts"][0]["group_hash"]
                == text.result().json()["audit"]["attempts"][0]["group_hash"]
            )
            history = await client.get("/v1/requests/" + audit["correlation_id"])
            assert PNG not in history.text and BODY["prompt"] not in history.text
            assert (await client.post(EDIT, json={**BODY, "image_base64": PNG})).status_code == 200
            assert sequence == ["generate", "finished", "text", "edit", "finished"]


def test_image_cli(tmp_path: Path, monkeypatch):
    def call(ctx, path, body):
        assert path == EDIT and body["image_base64"] == PNG
        return {
            "data": [{"b64_json": PNG}],
            "audit": {"output_sha256": hashlib.sha256(base64.b64decode(PNG)).hexdigest()},
        }

    monkeypatch.setattr(remote, "_call", call)
    source = tmp_path / "ref.png"
    source.write_bytes(base64.b64decode(PNG))
    output = tmp_path / "result.png"
    args = ["image", "edit", "--prompt", "new", "--image", str(source), "--output", str(output)]
    result = CliRunner().invoke(remote.app, args)
    assert result.exit_code == 0 and PNG not in result.output
    assert output.read_bytes() == source.read_bytes()
    assert CliRunner().invoke(remote.app, args).exit_code != 0
