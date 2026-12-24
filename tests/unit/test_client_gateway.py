"""Client gateway isolation, revocation and no retries."""

import asyncio
import json
from pathlib import Path

import httpx

from tools.client_gateway import create_gateway


def test_clients(tmp_path: Path) -> None:
    async def run() -> None:
        tmp_path.chmod(0o700)
        for key in ("a", "b"):
            path = tmp_path / f"{key}.token"
            path.write_text(key * 64)
            path.chmod(0o600)
        posted = []

        def upstream(r: httpx.Request) -> httpx.Response:
            assert r.headers["authorization"] == "Bearer " + "x" * 64
            assert r.url.host == "127.0.0.1" and r.url.port == 18787
            if r.url.path == "/v1/models":
                return httpx.Response(
                    200,
                    json={
                        "data": [
                            {"operations": [op]}
                            for op in ("chat", "embeddings", "images/generations")
                        ]
                    },
                )
            if r.url.path == "/v1/embeddings":
                assert r.headers["x-cortexmux-client"] == "a"
                payload = json.loads(r.content)
                assert payload["input"] == ["a", "b"] and payload["model"] == "embedding"
                assert payload["correlation_id"].startswith("ext_")
                return httpx.Response(
                    200,
                    json={
                        "data": [
                            {"index": 0, "embedding": [0.5]},
                            {"index": 1, "embedding": [0.2]},
                        ],
                        "audit": {"attempts": [{"queue_id": "q"}]},
                    },
                )
            if r.method == "POST":
                posted.append(json.loads(r.content)["correlation_id"])
                raise httpx.ReadTimeout("lost")
            if r.url.path.endswith(posted[0]):
                return httpx.Response(200, json={"audit": {"terminal": "success"}})
            return httpx.Response(404, json={})

        app = create_gateway(tmp_path, "x" * 64, httpx.MockTransport(upstream))
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as c:
            assert (await c.get("/health")).status_code == 401
            assert (await c.post("/v1/embeddings", json={})).status_code == 401
            for key in ("x", "z"):
                c.headers["authorization"] = "Bearer " + key * 64
                assert (await c.get("/health")).status_code == 401
            c.headers["authorization"] = "Bearer " + "a" * 64
            models = (await c.get("/v1/models")).json()["data"]
            assert [m["operations"] for m in models] == [["chat"], ["embeddings"]]
            c.headers["x-cortexmux-client"] = "impostor"
            result = (
                await c.post(
                    "/v1/embeddings",
                    json={"model": "embedding", "input": ["a", "b"], "correlation_id": "emb-test"},
                )
            ).json()
            assert result["audit"] == {
                "client_id": "a",
                "correlation_id": "emb-test",
                "attempts": [{"queue_id": "q"}],
            }
            assert [v["embedding"] for v in result["data"]] == [[0.5], [0.2]]
            assert (await c.post("/v1/images/generations")).status_code == 404
            assert (
                await c.post("/v1/chat/completions", json={"correlation_id": "testcase"})
            ).status_code == 502
            assert len(posted) == 1
            url = "/v1/requests/testcase"
            assert (await c.get(url)).json()["audit"]["client_id"] == "a"
            c.headers["authorization"] = "Bearer " + "b" * 64
            assert (await c.get(url)).status_code == 404
            path.rename(tmp_path / "revoked")
            assert (await c.get(url)).status_code == 401

    asyncio.run(run())
