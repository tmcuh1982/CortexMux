"""Text-only ACP v1 bridge for Paseo. No project filesystem or shell access."""

import asyncio
import json
import sys
from typing import Any
from uuid import uuid4

import httpx

from cortexmux.server import server_token


def _send(**fields: Any) -> None:
    print(json.dumps({"jsonrpc": "2.0", **fields}), flush=True)


class Bridge:
    """Keep a single conversation in memory per ACP process."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client
        self.session = ""
        self.history: list[dict[str, str]] = []
        self.pending: asyncio.Task[None] | None = None
        self.ready = False
        self.model = ""
        self.bindings: dict[str, str] = {}

    async def _new(self, rid: Any) -> None:
        try:
            response = await self.client.get("http://127.0.0.1:18787/v1/models", timeout=22)
            response.raise_for_status()
            bindings: dict[str, str] = {}
            models = []
            for item in response.json()["data"]:
                if item["provider"] != "mlx_vlm" or "chat" not in item["operations"]:
                    continue
                alias, binding, name = item["id"], item["binding_id"], item["physical_model"]
                if (
                    not all(isinstance(v, str) and v.strip() for v in (alias, binding, name))
                    or alias in bindings
                ):
                    raise ValueError
                bindings[alias] = binding
                models.append({"modelId": alias, "name": name})
            if "qwen" not in bindings:
                raise ValueError
        except (httpx.HTTPError, ValueError, TypeError, KeyError):
            _send(
                id=rid,
                error={
                    "code": -32000,
                    "message": "Catalogue Studio ou modèle par défaut indisponible.",
                },
            )
            return
        self.bindings = bindings
        self.model = "qwen"
        self.session = uuid4().hex
        self.history = []
        _send(
            id=rid,
            result={
                "sessionId": self.session,
                "models": {"currentModelId": self.model, "availableModels": models},
            },
        )

    async def _turn(self, rid: Any, messages: list[dict[str, str]]) -> None:
        cid = "paseo_" + uuid4().hex
        try:
            response = await self.client.post(
                "http://127.0.0.1:18787/v1/chat/completions",
                headers={"X-CortexMux-App": "paseo-local", "X-CortexMux-Agent": "paseo-acp"},
                json={
                    "model": self.model,
                    "binding_id": self.bindings[self.model],
                    "messages": messages,
                    "correlation_id": cid,
                },
            )
            response.raise_for_status()
            choice = response.json()["choices"][0]
            text = choice["message"]["content"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError
            self.history = [*messages, {"role": "assistant", "content": text}]
            _send(
                method="session/update",
                params={
                    "sessionId": self.session,
                    "update": {
                        "sessionUpdate": "agent_message_chunk",
                        "content": {"type": "text", "text": text},
                    },
                },
            )
            _send(
                id=rid,
                result={
                    "stopReason": "max_tokens"
                    if choice.get("finish_reason") == "length"
                    else "end_turn"
                },
            )
        except asyncio.CancelledError:
            _send(id=rid, result={"stopReason": "cancelled"})
        except (
            httpx.HTTPError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
        ) as exc:
            status = (
                str(exc.response.status_code)
                if isinstance(exc, httpx.HTTPStatusError)
                else "incertain"
            )
            _send(
                id=rid,
                error={
                    "code": -32000,
                    "message": f"CortexMux {status} ({cid}). Aucun renvoi automatique.",
                },
            )

    async def handle(self, request: dict[str, Any]) -> None:
        """Dispatch a request while leaving cancellation available during inference."""
        method = request.get("method")
        p = request.get("params", {})
        busy = self.pending is not None and not self.pending.done()
        if "id" not in request:
            if (
                method == "session/cancel"
                and isinstance(p, dict)
                and p.get("sessionId") == self.session
                and self.pending
                and busy
            ):
                self.pending.cancel()
                await self.pending
            return
        rid = request["id"]
        if not isinstance(p, dict) or request.get("jsonrpc") != "2.0":
            _send(id=rid, error={"code": -32600, "message": "Invalid request"})
        elif method == "initialize":
            self.ready = True
            _send(
                id=rid,
                result={
                    "protocolVersion": 1,
                    "agentCapabilities": {"loadSession": False},
                    "agentInfo": {"name": "cortexmux", "version": "0.2.0"},
                },
            )
        elif method == "session/new" and self.ready and not busy:
            await self._new(rid)
        elif method == "session/set_model":
            model = p.get("modelId")
            if (
                busy
                or not self.session
                or p.get("sessionId") != self.session
                or not isinstance(model, str)
                or model not in self.bindings
            ):
                _send(id=rid, error={"code": -32602, "message": "Modèle ou session indisponible."})
                return
            self.model = model
            _send(id=rid, result={})
        elif (
            method == "session/prompt"
            and self.session
            and self.session == p.get("sessionId")
            and not busy
        ):
            blocks = p.get("prompt")
            if (
                not isinstance(blocks, list)
                or not blocks
                or not all(
                    isinstance(b, dict)
                    and b.get("type") == "text"
                    and isinstance(b.get("text"), str)
                    for b in blocks
                )
            ):
                _send(id=rid, error={"code": -32602, "message": "Texte uniquement."})
                return
            text = "\n".join(b["text"] for b in blocks)
            messages = [*self.history, {"role": "user", "content": text}]
            if (
                not text.strip()
                or len(messages) > 128
                or sum(len(m["content"].encode()) for m in messages) > 200000
            ):
                _send(
                    id=rid,
                    error={"code": -32602, "message": "Message vide ou conversation trop longue."},
                )
                return
            self.pending = asyncio.create_task(self._turn(rid, messages))
            await asyncio.sleep(0)
        else:
            _send(
                id=rid,
                error={
                    "code": -32602 if method in ("session/new", "session/prompt") else -32601,
                    "message": "Session indisponible ou méthode non prise en charge.",
                },
            )


async def _main() -> None:
    async with httpx.AsyncClient(
        headers={"Authorization": "Bearer " + server_token()},
        trust_env=False,
        follow_redirects=False,
        timeout=httpx.Timeout(600, connect=5),
    ) as client:
        bridge = Bridge(client)
        while line := await asyncio.to_thread(sys.stdin.buffer.readline):
            try:
                request = json.loads(line)
                if not isinstance(request, dict):
                    raise ValueError
                await bridge.handle(request)
            except (ValueError, RecursionError):
                _send(id=None, error={"code": -32700, "message": "Invalid JSON"})
        if bridge.pending:
            bridge.pending.cancel()
            await bridge.pending


if __name__ == "__main__":
    asyncio.run(_main())
