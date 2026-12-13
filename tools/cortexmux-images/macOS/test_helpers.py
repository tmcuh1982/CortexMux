"""Offline desktop client checks with synthetic API responses."""

import base64
import hashlib
import io
import json

import httpx
import Ideas
import pytest
import Render


def test_suggestions_use_text_and_pin_model():
    row = {
        "id": "test",
        "provider": "mlx_vlm",
        "operations": ["structured"],
        "physical_model": "synthetic",
        "binding_id": "pinned",
        "strict_json_schema": True,
    }

    def handler(request):
        if request.method == "GET":
            return httpx.Response(200, json={"data": [row]})
        assert request.url.path == "/v1/structured"
        data = json.loads(request.content)
        assert data["binding_id"] == "pinned" and "image_base64" not in data
        assert data["strict_json_schema"] and data["think"] is False
        return httpx.Response(
            200,
            json={
                "parsed": {"prompts": ["red", "blue"]},
                "audit": {"reported_model": "synthetic", "identity_verified": True},
            },
        )

    body = dict(model="test", binding_id="pinned", count=2, edit=True, prompt="color")
    with httpx.Client(
        transport=httpx.MockTransport(handler), base_url="http://localhost/v1/"
    ) as client:
        assert Ideas.request(client, body) == ["red", "blue"]
        with pytest.raises(SystemExit) as failure:
            Ideas.request(client, {**body, "binding_id": "obsolete"})
        assert failure.value.code == 6


@pytest.mark.parametrize("operation", ["generations", "edits"])
def test_verify_png_before_returning_bytes(monkeypatch, operation):
    png = b"\x89PNG\r\n\x1a\nfixture"
    encoded = base64.b64encode(png).decode()
    body = {"prompt": "teapot"}
    if operation == "edits":
        body["image_base64"] = encoded

    def handler(request):
        assert request.url.path == "/v1/images/" + operation
        assert json.loads(request.content)["model"] == "qwen-image-2.1"
        return httpx.Response(
            200,
            json={
                "data": [{"b64_json": encoded}],
                "audit": {"output_sha256": hashlib.sha256(png).hexdigest()},
            },
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    output = io.BytesIO()
    monkeypatch.setattr(Render.httpx, "Client", lambda **kwargs: client)
    monkeypatch.setattr(Render, "server_token", lambda: "synthetic")
    monkeypatch.setattr(Render.sys, "stdin", io.StringIO(json.dumps(body)))
    monkeypatch.setattr(Render.sys, "stdout", io.TextIOWrapper(output))
    Render.main()
    assert output.getvalue() == png
