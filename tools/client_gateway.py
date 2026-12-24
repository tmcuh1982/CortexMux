"""Loopback-only multi-client entry point for CortexMux behind Tailscale Serve."""

import asyncio
import hashlib
import hmac
import json
import os
import re
import stat
from contextlib import nullcontext
from pathlib import Path
from uuid import uuid4

import httpx
from starlette.applications import Starlette
from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from cortexmux.server import server_token


def _private(path: Path, directory: bool = False) -> bool:
    info = path.lstat()
    return (
        info.st_uid == os.getuid()
        and not info.st_mode & 0o077
        and (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
    )


def _identity(root: Path, request: Request, master: str) -> str | None:
    headers = request.headers.getlist("authorization")
    if len(headers) != 1 or not _private(root, True):
        return None
    matches = []
    for path in root.glob("*.token"):
        if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,47}", path.stem) or not _private(path):
            continue
        key = path.read_bytes().strip()
        if (
            re.fullmatch(rb"[A-Za-z0-9_-]{43,128}", key)
            and hmac.compare_digest(headers[0].encode(), b"Bearer " + key)
            and not hmac.compare_digest(key, master.encode())
        ):
            matches.append(path.stem)
    return matches[0] if len(matches) == 1 else None


def create_gateway(
    root: Path, master: str, transport: httpx.AsyncBaseTransport | None = None
) -> Starlette:
    """Authenticate each request independently and scope receipts to one client."""
    gate = asyncio.Semaphore(1)

    async def dispatch(request: Request) -> Response:
        try:
            name = _identity(root, request, master)
        except OSError:
            name = None
        if not name:
            return Response(status_code=401)
        route = request.url.path
        body = None
        cid = request.path_params.get("cid")
        try:
            if request.method == "POST":
                if (
                    request.headers.get("content-type", "").split(";")[0].strip().lower()
                    != "application/json"
                ):
                    return Response(status_code=415)
                buf = bytearray()
                async with asyncio.timeout(15):
                    async for part in request.stream():
                        if len(buf) + len(part) > 1048576:
                            return Response(status_code=413)
                        buf.extend(part)
                body = json.loads(buf)
                if not isinstance(body, dict):
                    return Response(status_code=400)
                cid = body.get("correlation_id", uuid4().hex)
            if cid is not None or body is not None:
                if not isinstance(cid, str) or not re.fullmatch("[A-Za-z0-9_-]{8,64}", cid):
                    return Response(status_code=400)
                digest = hmac.new(
                    master.encode(), f"{name}:{cid}".encode(), hashlib.sha256
                ).hexdigest()
                internal = "ext_" + digest[:60]
                if body is None:
                    route = "/v1/requests/" + internal
                else:
                    body["correlation_id"] = internal
            if body is not None and gate.locked():
                return Response(status_code=429)
            async with (
                gate if body is not None else nullcontext(),
                httpx.AsyncClient(
                    transport=transport,
                    trust_env=False,
                    follow_redirects=False,
                    timeout=httpx.Timeout(900, connect=5),
                ) as client,
            ):
                result = await client.request(
                    request.method,
                    "http://127.0.0.1:18787" + route,
                    headers={
                        "Authorization": "Bearer " + master,
                        "X-CortexMux-Client": name,
                        "X-CortexMux-Agent": agent
                        if re.fullmatch(
                            r"[A-Za-z][A-Za-z0-9._-]{0,47}",
                            agent := request.headers.get("x-cortexmux-agent", ""),
                        )
                        else "",
                    },
                    json=body,
                )
            if result.is_redirect:
                return Response(status_code=502)
            data = result.json()
            if isinstance(data.get("audit"), dict):
                data["audit"]["correlation_id"] = cid
                data["audit"]["client_id"] = name
            if route == "/v1/models" and result.is_success:
                data["data"] = [
                    m for m in data["data"] if {"chat", "embeddings"}.intersection(m["operations"])
                ]
            return JSONResponse(
                data, status_code=result.status_code, headers={"Cache-Control": "no-store"}
            )
        except (ClientDisconnect, ValueError, RecursionError, TypeError):
            return Response(status_code=400)
        except (TimeoutError, httpx.HTTPError):
            return Response(status_code=502)

    return Starlette(
        routes=[
            Route(path, dispatch, methods=["GET"])
            for path in ("/health", "/v1/models", "/v1/requests/{cid}")
        ]
        + [
            Route(path, dispatch, methods=["POST"])
            for path in ("/v1/chat/completions", "/v1/embeddings")
        ]
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        create_gateway(
            Path.home() / "Library/Application Support/cortexmux/clients", server_token()
        ),
        host="127.0.0.1",
        port=18788,
        proxy_headers=False,
        access_log=False,
        limit_concurrency=24,
    )
