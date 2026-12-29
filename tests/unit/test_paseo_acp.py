"""The Paseo ACP bridge forwards cwd and bounded project context to the model.

The ACP client and the model server are both simulated: the fake client
answers ``fs/read_text_file`` from a temporary project tree, and the fake
model only answers from the project files when the bridge actually injected
them into the system message (otherwise it plays the generic
"first exchange, no access" failure this bridge exists to prevent).
"""

import asyncio
import itertools
import json
from pathlib import Path

import httpx
import pytest

from tools.paseo_acp import MAX_FILE_CHARS, MAX_ONDEMAND_READS, Bridge, ClientRequestError

MARKER = "MARKER_INSTRUCTIONS_PROJET"


class FakeClient:
    """Simulated ACP client filesystem, optionally failing chosen paths."""

    def __init__(self, *, fail: dict[str, str] | None = None) -> None:
        self.calls: list[str] = []
        self.fail = fail or {}

    async def requester(self, method: str, params: dict) -> dict:
        path = params["path"]
        self.calls.append(path)
        if method != "fs/read_text_file":
            raise ClientRequestError(f"{method}: méthode non simulée")
        if path in self.fail:
            raise ClientRequestError(f"erreur renvoyée par le client ACP: {self.fail[path]}")
        return {"content": Path(path).read_text(encoding="utf-8")}


def make_bridge(
    fake: FakeClient,
    captured: list[dict],
    sent: list[dict],
    *,
    script: list[str] | None = None,
) -> Bridge:
    calls = itertools.count()

    async def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/models":
            return httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "id": "qwen",
                            "binding_id": "binding-qwen",
                            "physical_model": "QwenTest",
                            "provider": "mlx_vlm",
                            "operations": ["chat"],
                        }
                    ]
                },
            )
        body = json.loads(request.content)
        captured.append(body)
        index = next(calls)
        if script is not None and index < len(script):
            answer = script[index]
        else:
            system = (
                body["messages"][0]["content"] if body["messages"][0]["role"] == "system" else ""
            )
            if MARKER in system and "coordinateur" in system:
                answer = (
                    "Oui, le coordinateur est décrit dans docs/guide.md:1, "
                    "d'après le résumé fourni."
                )
            elif (
                "Lecture impossible" in system or "non déclarée" in system or "cwd absent" in system
            ):
                answer = "Limitation exacte constatée dans le contexte système fourni."
            else:
                answer = "premier échange, aucun accès au projet"
        return httpx.Response(
            200,
            json={
                "id": "test",
                "model": "qwen",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": answer},
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return Bridge(client, send=lambda **fields: sent.append(fields), requester=fake.requester)


async def open_session(
    bridge: Bridge, sent: list[dict], *, root: Path | None, read_declared: bool = True
) -> str:
    await bridge.handle(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": 1,
                "clientCapabilities": {
                    "fs": {"readTextFile": read_declared},
                    "terminal": True,
                },
            },
        }
    )
    params: dict = {"mcpServers": []}
    if root is not None:
        params["cwd"] = str(root)
    await bridge.handle({"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": params})
    session = sent[-1]["result"]["sessionId"]
    assert bridge.cwd == (str(root) if root is not None else "")
    return session


async def ask(bridge: Bridge, sent: list[dict], session: str, text: str) -> str:
    await bridge.handle(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "session/prompt",
            "params": {
                "sessionId": session,
                "prompt": [{"type": "text", "text": text}],
            },
        }
    )
    assert bridge.pending is not None
    await bridge.pending
    chunks = [
        item["params"]["update"]["content"]["text"]
        for item in sent
        if item.get("method") == "session/update"
    ]
    return "\n".join(chunks)


def system_of(captured: list[dict]) -> str:
    return captured[-1]["messages"][0]["content"]


@pytest.mark.asyncio
async def test_cwd_agents_and_linked_files_reach_the_model(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "AGENTS.md").write_text(
        f"# Projet\n{MARKER}: le coordinateur répartit les mandats.\n"
        "Lire [le guide](docs/guide.md) au démarrage.\n"
        "Voir aussi [hors projet](../secret.md).\n",
        encoding="utf-8",
    )
    (tmp_path / "docs" / "guide.md").write_text(
        "Le coordinateur vérifie les reçus.\nLire [le détail](deep.md).\n", encoding="utf-8"
    )
    (tmp_path / "docs" / "deep.md").write_text("Détail du rôle.\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=tmp_path)
    answer = await ask(bridge, sent, session, "tu connais le coordinateur ?")

    system = system_of(captured)
    assert str(tmp_path) in system
    assert MARKER in system
    assert "0002|" in system  # line numbering for file:line citations
    assert "docs/guide.md" in system and "vérifie les reçus" in system
    assert "deep.md" in system  # depth-2 link followed
    assert "fs/read_text_file du client ACP" in system  # provenance
    assert "Référence ignorée hors cwd" in system
    assert not any("secret.md" in call for call in fake.calls)
    assert "ce résumé EST l'historique" in system
    assert "premier échange" not in answer and "aucun accès" not in answer
    assert "docs/guide.md:1" in answer


@pytest.mark.asyncio
async def test_missing_agents_md_reports_the_exact_read_error(tmp_path: Path) -> None:
    missing = str(tmp_path / "AGENTS.md")
    fake = FakeClient(fail={missing: "ENOENT: no such file or directory"})
    captured, sent = [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=tmp_path)
    answer = await ask(bridge, sent, session, "bonjour")

    system = system_of(captured)
    assert "Lecture impossible" in system
    assert "ENOENT: no such file or directory" in system
    assert MARKER not in system
    assert "Limitation exacte" in answer


@pytest.mark.asyncio
async def test_oversized_agents_md_is_bounded(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text(
        f"{MARKER} coordinateur.\n" + ("x" * 60_000) + "\n", encoding="utf-8"
    )
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=tmp_path)
    await ask(bridge, sent, session, "bonjour")

    system = system_of(captured)
    assert MARKER in system
    assert "tronqué à la borne locale" in system
    assert len(system) < MAX_FILE_CHARS * 3


@pytest.mark.asyncio
async def test_undeclared_capability_is_reported_and_never_called(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text(f"{MARKER} coordinateur\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=tmp_path, read_declared=False)
    answer = await ask(bridge, sent, session, "bonjour")

    system = system_of(captured)
    assert fake.calls == []
    assert "fs.readTextFile non déclarée" in system
    assert "False" in system
    assert "Limitation exacte" in answer


@pytest.mark.asyncio
async def test_missing_cwd_is_reported(tmp_path: Path) -> None:
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=None)
    answer = await ask(bridge, sent, session, "bonjour")

    system = system_of(captured)
    assert fake.calls == []
    assert "cwd absent des paramètres session/new" in system
    assert "Limitation exacte" in answer


@pytest.mark.asyncio
async def test_cancel_during_startup_read_stops_the_turn(tmp_path: Path) -> None:
    sent: list[dict] = []

    async def hanging_requester(method: str, params: dict) -> dict:
        await asyncio.sleep(30)
        raise AssertionError("unreachable")

    fake, captured2, sent2 = FakeClient(), [], []
    bridge2 = make_bridge(fake, captured2, sent2)
    bridge2._requester = hanging_requester
    bridge2._send = lambda **fields: sent.append(fields)
    session = await open_session(bridge2, sent, root=tmp_path)
    await bridge2.handle(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "session/prompt",
            "params": {
                "sessionId": session,
                "prompt": [{"type": "text", "text": "bonjour"}],
            },
        }
    )
    cancel = asyncio.create_task(
        bridge2.handle(
            {
                "jsonrpc": "2.0",
                "method": "session/cancel",
                "params": {"sessionId": session},
            }
        )
    )
    await asyncio.wait_for(cancel, timeout=5)
    assert bridge2.pending is not None and bridge2.pending.done()
    assert any(
        item.get("result", {}).get("stopReason") == "cancelled" for item in sent if "result" in item
    )
    assert captured2 == []


@pytest.mark.asyncio
async def test_resumed_history_after_provider_switch_is_recognised(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text(
        f"{MARKER}: le coordinateur répartit les mandats.\n", encoding="utf-8"
    )
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=tmp_path)
    answer = await ask(
        bridge,
        sent,
        session,
        "Résumé transmis par le client: l'utilisateur a défini le coordinateur. "
        "tu connais le coordinateur ?",
    )

    system = system_of(captured)
    assert "ne prétends pas que la conversation commence" in system
    assert "docs/guide.md:1" in answer
    assert "premier échange" not in answer


@pytest.mark.asyncio
async def test_bare_quoted_names_are_loaded(tmp_path: Path) -> None:
    (tmp_path / "Docs").mkdir()
    (tmp_path / "AGENTS.md").write_text(
        f"# Projet\n{MARKER}: le coordinateur répartit les mandats.\n"
        "Voir `Docs/team.md` et `notes.txt`.\n",
        encoding="utf-8",
    )
    (tmp_path / "Docs" / "team.md").write_text("Équipe du coordinateur.\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("Notes diverses.\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent)
    session = await open_session(bridge, sent, root=tmp_path)
    await ask(bridge, sent, session, "bonjour")

    system = system_of(captured)
    assert "Docs/team.md" in system and "Équipe du coordinateur" in system
    assert "notes.txt" in system and "Notes diverses" in system


@pytest.mark.asyncio
async def test_on_demand_read_feeds_the_model_and_stays_out_of_the_client(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "AGENTS.md").write_text(f"# Projet\n{MARKER} coordinateur.\n", encoding="utf-8")
    (tmp_path / "docs" / "guide.md").write_text("GUIDE_SECRET: le détail.\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(
        fake,
        captured,
        sent,
        script=["[[read: docs/guide.md]]", "Lu: GUIDE_SECRET dans docs/guide.md:1."],
    )
    session = await open_session(bridge, sent, root=tmp_path)
    answer = await ask(bridge, sent, session, "quel est le détail ?")

    assert answer == "Lu: GUIDE_SECRET dans docs/guide.md:1."
    assert str(tmp_path / "docs" / "guide.md") in fake.calls
    second = captured[1]["messages"]
    assert any(
        m["role"] == "user" and "GUIDE_SECRET" in m["content"] and "0001|" in m["content"]
        for m in second
    )
    # regression: the server deduplicates by correlation_id, so each inference
    # in an on-demand turn must carry a distinct one (else duplicate_request 409).
    assert captured[0]["max_tokens"] == 16384
    assert captured[0]["correlation_id"] != captured[1]["correlation_id"]
    assert captured[0]["correlation_id"].startswith("paseo_")
    chunks = [
        item["params"]["update"]["content"]["text"]
        for item in sent
        if item.get("method") == "session/update"
    ]
    assert chunks == ["Lu: GUIDE_SECRET dans docs/guide.md:1."]
    assert len(bridge.history) == 4  # user, marker, file block, final answer


@pytest.mark.asyncio
async def test_on_demand_read_cap_stops_the_loop(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "AGENTS.md").write_text(f"# Projet\n{MARKER} coordinateur.\n", encoding="utf-8")
    (tmp_path / "docs" / "a.md").write_text("A.\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(fake, captured, sent, script=["[[read: docs/a.md]]"] * 10)
    session = await open_session(bridge, sent, root=tmp_path)
    answer = await ask(bridge, sent, session, "bonjour")

    assert "ignoré" in answer and "borne de" in answer
    assert len(captured) == MAX_ONDEMAND_READS + 1
    assert fake.calls.count(str(tmp_path / "docs" / "a.md")) == MAX_ONDEMAND_READS


@pytest.mark.asyncio
async def test_on_demand_read_outside_cwd_is_refused(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text(f"# Projet\n{MARKER} coordinateur.\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(
        fake,
        captured,
        sent,
        script=["[[read: ../secret.md]]", "Refus constaté."],
    )
    session = await open_session(bridge, sent, root=tmp_path)
    answer = await ask(bridge, sent, session, "bonjour")

    assert answer == "Refus constaté."
    second = captured[1]["messages"]
    assert any(m["role"] == "user" and "refusé: hors du cwd" in m["content"] for m in second)
    assert not any("secret.md" in call for call in fake.calls)


@pytest.mark.asyncio
async def test_on_demand_read_without_capability_is_reported(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text(f"# Projet\n{MARKER} coordinateur.\n", encoding="utf-8")
    fake, captured, sent = FakeClient(), [], []
    bridge = make_bridge(
        fake,
        captured,
        sent,
        script=["[[read: AGENTS.md]]", "Capacité manquante constatée."],
    )
    session = await open_session(bridge, sent, root=tmp_path, read_declared=False)
    answer = await ask(bridge, sent, session, "bonjour")

    assert answer == "Capacité manquante constatée."
    second = captured[1]["messages"]
    assert any(
        m["role"] == "user" and "fs.readTextFile non déclarée" in m["content"] for m in second
    )
    assert fake.calls == []


async def test_partial_answer_waits_for_explicit_continuation():
    calls = []
    sent = []
    partial = "Texte incomplet [[read: secret.md]]"

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content))
        assert request.headers["X-CortexMux-Partial"] == "1"
        if len(calls) == 1:
            return httpx.Response(
                422,
                json={
                    "partial_content": partial,
                    "audit": {
                        "terminal": "output_truncated",
                        "finish_reason": "length",
                        "identity_verified": True,
                        "max_tokens": 16384,
                    },
                },
            )
        return httpx.Response(200, json={"choices": [{"message": {"content": "La suite."}}]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        b = Bridge(client, send=lambda **fields: sent.append(fields))
        b.session = "session"
        b.model = "qwen"
        b.bindings = {"qwen": "binding"}
        first = await ask(b, sent, b.session, "Début")
        assert partial in first and "Continue" in first and len(calls) == 1
        assert sent[-1]["result"]["stopReason"] == "max_tokens"
        assert "La suite." in await ask(b, sent, b.session, "Continue")
        assert calls[1]["messages"][-2] == {"role": "assistant", "content": partial}
        assert calls[0]["correlation_id"] != calls[1]["correlation_id"]


async def test_live_budget_is_selected_by_gateway():
    requests = []

    def handler(request):
        if request.method == "GET":
            return httpx.Response(
                200,
                json={
                    "data": [
                        dict(
                            id="qwen",
                            provider="mlx_vlm",
                            operations=["chat"],
                            binding_id="b",
                            physical_model="test",
                        )
                    ],
                    "capabilities": {
                        "qwen": {
                            "default_max_tokens": 23456,
                            "chat_messages": 4096,
                            "text_body_bytes": 8388608,
                        }
                    },
                },
            )
        requests.append(json.loads(request.content))
        return httpx.Response(
            200, json={"choices": [{"message": {"content": "OK"}}], "audit": {"max_tokens": 23456}}
        )

    sent = []
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        b = Bridge(client, send=lambda **fields: sent.append(fields))
        session = await open_session(b, sent, root=None, read_declared=False)
        await ask(b, sent, session, "a" * 210000)
        assert len(requests) == 1 and "max_tokens" not in requests[0]
