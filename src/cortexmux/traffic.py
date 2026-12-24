"""Opt-in CM09 accounting, independent from admission and response delivery."""

from __future__ import annotations

import asyncio
import logging
import re
import sqlite3
import time
from collections.abc import Mapping
from contextlib import closing
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any

LOG = logging.getLogger(__name__)
_SCHEMA = """CREATE TABLE IF NOT EXISTS calls(
 id TEXT PRIMARY KEY, at REAL, client TEXT, app TEXT, agent TEXT,
 api TEXT, model TEXT, terminal TEXT, incoming INTEGER, outgoing INTEGER)"""


def _label(value: str) -> str:
    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9._-]{0,47}", value) and not value.lower().startswith(
        ("sk-", "bearer", "ghp_", "eyj")
    ):
        return value
    return ""


def _count(usage: dict[str, Any], primary: str, alternate: str) -> int | None:
    for name in (primary, alternate):
        n = usage.get(name)
        if type(n) is int and 0 <= n <= 2**53 - 1:
            return n
    return None


@dataclass
class Call:
    """A single inference context. No request or response body is held."""

    writer: Traffic
    client: str
    app: str
    agent: str
    api: str
    model: str
    key: str = ""

    def enter(self, key: str) -> None:
        """Publish identity as soon as the queue transaction has committed."""
        self.key = key
        self.finish("pending", {})

    def finish(self, terminal: str, metadata: dict[str, Any]) -> None:
        """Replace pending metadata with the final usage, once per queue ID."""
        if not self.key:
            return
        usage = metadata.get("usage")
        if not isinstance(usage, dict):
            usage = {}
        try:
            self.writer.buffer.put_nowait(
                (
                    self.key,
                    time.time(),
                    self.client,
                    self.app,
                    self.agent,
                    self.api,
                    self.model,
                    terminal,
                    _count(usage, "prompt_tokens", "input_tokens"),
                    _count(usage, "completion_tokens", "output_tokens"),
                )
            )
        except asyncio.QueueFull:
            LOG.warning("CM09 buffer full; sample skipped")


current_call: ContextVar[Call | None] = ContextVar("cm09", default=None)


class Traffic:
    """Single background writer with a bounded nonblocking producer queue."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.buffer: asyncio.Queue[tuple[Any, ...] | None] = asyncio.Queue(1024)
        self.last_purge = 0.0

    def begin(self, headers: Mapping[str, str], api: str, model: str) -> Call:
        """Keep gateway-resolved identity separate from declared client labels."""
        client = _label(headers.get("x-cortexmux-client", ""))
        app = client or _label(headers.get("x-cortexmux-app", ""))
        return Call(self, client, app, _label(headers.get("x-cortexmux-agent", "")), api, model)

    def _write(self, row: tuple[Any, ...]) -> None:
        with closing(sqlite3.connect(self.path, timeout=0.5)) as db, db:
            db.execute(_SCHEMA)
            db.execute("INSERT OR REPLACE INTO calls VALUES(?,?,?,?,?,?,?,?,?,?)", row)
            if time.time() - self.last_purge > 3600:
                db.execute("DELETE FROM calls WHERE at<?", (time.time() - 30 * 86400,))
                self.last_purge = time.time()

    async def run(self) -> None:
        """Drain in submission order, isolating all database work from inference."""
        while (row := await self.buffer.get()) is not None:
            try:
                await asyncio.to_thread(self._write, row)
            except (OSError, sqlite3.Error):
                LOG.warning("CM09 store unavailable; sample skipped")
