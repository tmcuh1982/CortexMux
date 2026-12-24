"""CM09: read-only Studio queue observer, behind a dedicated Tailscale Serve route."""

import asyncio
import hashlib
import json
import logging
import os
import sqlite3
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, closing, suppress
from pathlib import Path
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

ROOT = Path(__file__).resolve().parent
RETENTION = 30 * 86400
END = {
    "inference_completed": "ok",
    "queue_expired": "expired",
    "queue_cancelled": "cancel",
    "uncertain": "uncertain",
    "inference_failed": "failed",
    "lease_recovered": "recovered",
    "lease_quarantined": "quarantine",
}


def _read(source: Path, after: int) -> tuple[list[Any], list[Any]]:
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=0.15)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        events = db.execute(
            "SELECT rowid,id,m,at,event,attempt FROM events WHERE rowid>=? ORDER BY rowid", (after,)
        ).fetchall()
        live = db.execute(
            "SELECT id,m,entered,attempt,token IS NOT NULL,lease FROM jobs"
        ).fetchall()
    return events, live


class Archive:
    """Maintain a private, content-free index. Never write into the queue."""

    def __init__(self, source: Path, target: Path, names: dict[str, str]) -> None:
        self.source = source
        self.target = target
        self.names = names
        self.cursor = 0
        self.previous: tuple[Any, ...] | None = None
        self.pruned = 0.0
        self.rows: list[dict[str, Any]] = []
        with closing(sqlite3.connect(target)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS history(id TEXT PRIMARY KEY, updated REAL, body TEXT)"
            )
            db.execute("CREATE INDEX IF NOT EXISTS recent ON history(updated)")

    def refresh(self, now: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Sample one short WAL snapshot and project it onto the private history."""
        events, jobs = _read(self.source, self.cursor)
        if self.previous:
            if not events or events[0] != self.previous:
                events, jobs = _read(self.source, 0)
            else:
                events = events[1:]
        if events or not self.pruned or now - self.pruned > 300:
            with closing(sqlite3.connect(self.target)) as db:
                changed: dict[str, dict[str, Any]] = {}
                for _, key, model, at, event, attempt in events:
                    if key not in changed:
                        old = db.execute("SELECT body FROM history WHERE id=?", (key,)).fetchone()
                        changed[key] = (
                            json.loads(old[0])
                            if old
                            else {
                                "id": key,
                                "model": self.names.get(model, "inconnu"),
                                "first": at,
                                "status": "partial",
                                "steps": {},
                            }
                        )
                    item = changed[key]
                    if at < item.get("last", 0):
                        continue
                    item.update(
                        last=at, attempt=attempt, event=event, status=END.get(event, "partial")
                    )
                    item["steps"].setdefault(event, at)
                with db:
                    db.executemany(
                        "INSERT OR REPLACE INTO history VALUES(?,?,?)",
                        [(k, v["last"], json.dumps(v)) for k, v in changed.items()],
                    )
                    db.execute("DELETE FROM history WHERE updated<?", (now - RETENTION,))
                self.rows = [
                    json.loads(r[0])
                    for r in db.execute("SELECT body FROM history ORDER BY updated DESC")
                ]
            self.pruned = now
            if events:
                self.previous = events[-1]
                self.cursor = events[-1][0]
        active = []
        for key, model, entered, attempt, held, lease in jobs:
            status = "active" if held else "waiting"
            if lease is not None and lease <= now:
                status = "quarantine" if held else "expired"
            active.append(
                dict(
                    id=key,
                    model=self.names.get(model, "inconnu"),
                    first=entered,
                    attempt=attempt,
                    status=status,
                )
            )
        return self.rows, active


def _traffic(path: Path, now: float) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)) as db:
        db.row_factory = sqlite3.Row
        return {
            r["id"]: dict(r)
            for r in db.execute(
                "SELECT id,app,agent,client,api,incoming,outgoing,terminal FROM calls WHERE at>=?",
                (now - RETENTION,),
            )
        }


def _stats(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        key = (row.get("api", ""), row.get("app", ""))
        if not key[0]:
            continue
        group = groups.setdefault(
            key,
            dict(
                api=key[0],
                app=key[1],
                calls=0,
                incoming=0,
                outgoing=0,
                n_incoming=0,
                n_outgoing=0,
                success=0,
            ),
        )
        group["calls"] += 1
        group["success"] += int(row.get("terminal") == "success")
        for field in ("incoming", "outgoing"):
            if row.get(field) is not None:
                group[field] += row[field]
                group["n_" + field] += 1
    return sorted(groups.values(), key=lambda g: (g["api"], g["app"]))


def _report(
    snapshot: dict[str, Any],
    hours: int,
    model: str,
    status: str,
    page: int,
    query: str,
    app: str = "",
    agent: str = "",
    api: str = "",
) -> dict[str, Any]:
    now = snapshot["at"]
    start = now - hours * 3600
    history = snapshot["rows"]
    traffic = snapshot.get("traffic", {})
    running = {j["id"]: j | traffic.get(j["id"], {}) for j in snapshot["live"]}
    options = {k: sorted({r[k] for r in traffic.values() if r[k]}) for k in ("app", "agent", "api")}
    rows = []
    bins = [0] * 48
    for item in history:
        if model and item["model"] != model:
            continue
        row = item | traffic.get(item["id"], {}) | running.get(item["id"], {})
        if any(
            value and (row.get(field) or "?") != value
            for field, value in (("app", app), ("agent", agent), ("api", api))
        ):
            continue
        if row["last"] < start and row["id"] not in running:
            continue
        if status and status != row["status"]:
            continue
        if query and query not in row["id"]:
            continue
        rows.append(row)
        at = row["steps"].get("queue_entered", 0)
        if start <= at <= now:
            bins[min(47, int((at - start) * 48 / (now - start)))] += 1
    waits = sorted(
        r["steps"]["queue_admitted"] - r["steps"]["queue_entered"]
        for r in rows
        if {"queue_admitted", "queue_entered"} <= r["steps"].keys()
    )
    return dict(
        at=now,
        engine=snapshot["engine"],
        live=list(running.values()),
        stats=_stats(rows),
        options=options,
        unattributed=sum(not row.get("api") for row in rows),
        accounting=snapshot.get("accounting", False),
        models=snapshot["models"],
        bins=bins,
        total=len(rows),
        since=min((r["first"] for r in history), default=now),
        ok=sum(r["status"] == "ok" for r in rows),
        p95=waits[(95 * len(waits) - 1) // 100] if waits else None,
        rows=rows[page * 25 : page * 25 + 25],
    )


async def _observe(app: Starlette) -> None:
    from cortexmux.core.config import CortexMuxConfig
    from cortexmux.providers.mlx.telemetry import DashboardMonitor
    from cortexmux.queue import MemoryBudget

    conf = CortexMuxConfig.load(path=str(ROOT.parent / "server.toml"), environ={})
    coord = conf.providers.mlx_vlm.coordinator
    if coord is None or coord.dashboard is None:
        raise RuntimeError("CM02 dashboard configuration required")
    models = {v.model: k for k, v in conf.server.models.items()}
    names = {
        hashlib.sha256(coord.aliases.get(k, k).encode()).hexdigest(): v for k, v in models.items()
    }
    archive = Archive(ROOT.parent.parent / "server-cm02.sqlite3", ROOT / "history.sqlite3", names)
    # Only current, ceiling and residency are read. No capacity projections.
    budgets = {k: MemoryBudget(weights=1, additional_kv=0, prefill=0, margin=0) for k in models}
    monitor = None
    try:
        while True:
            engine: dict[str, Any] = {"activity": "unknown"}
            try:
                if monitor is None:
                    settings = (
                        Path.home() / "Library/Application Support/oMLX-8081/state/settings.json"
                    )
                    if settings.stat().st_mode & 0o077 or settings.stat().st_uid != os.getuid():
                        raise PermissionError
                    env = coord.dashboard.token_env
                    os.environ[env] = json.loads(settings.read_text())["auth"]["api_key"]
                    try:
                        monitor = DashboardMonitor(coord.dashboard)
                    finally:
                        os.environ.pop(env, None)
                reading = await monitor.snapshot(budgets)
                engine["activity"] = reading.activity
                if reading.memory:
                    measure = next(iter(reading.memory.values()))
                    engine.update(
                        current=measure.current,
                        ceiling=measure.ceiling,
                        resident=[models[k] for k, v in reading.memory.items() if v.resident],
                    )
            except Exception:
                logging.warning("Telemetry unavailable")
            try:
                rows, live = await asyncio.to_thread(archive.refresh, time.time())
                path = ROOT / "calls.sqlite3"
                try:
                    traffic = await asyncio.to_thread(_traffic, path, time.time())
                    accounting = path.exists()
                except sqlite3.Error:
                    accounting = False
                    traffic = {}
                app.state.snapshot = dict(
                    traffic=traffic,
                    accounting=accounting,
                    at=time.time(),
                    rows=rows,
                    live=live,
                    engine=engine,
                    models=sorted(models.values()),
                )
            except (OSError, sqlite3.Error, ValueError):
                logging.warning("Queue snapshot unavailable")
            await asyncio.sleep(3)
    finally:
        if monitor is not None:
            await monitor.close()


@asynccontextmanager
async def _lifespan(app: Starlette) -> AsyncIterator[None]:
    task = asyncio.create_task(_observe(app))
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


def create_app(login: str, host: str) -> Starlette:
    """Require the Studio owner's Tailscale Serve identity, without API keys."""
    if not login.strip() or not host.strip():
        raise ValueError
    assets = {
        "/": ("index.html", "text/html"),
        "/app.js": ("app.js", "text/javascript"),
        "/style.css": ("style.css", "text/css"),
    }

    async def serve(request: Request) -> Response:
        if request.headers.getlist("tailscale-user-login") != [login] or request.headers.getlist(
            "host"
        ) != [host]:
            return Response(status_code=403)
        headers = {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": (
                "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
            ),
            "Referrer-Policy": "no-referrer",
        }
        if request.url.path in assets:
            file, mime = assets[request.url.path]
            return Response((ROOT / file).read_bytes(), media_type=mime, headers=headers)
        snapshot = getattr(request.app.state, "snapshot", None)
        if not snapshot or time.time() - snapshot["at"] > 12:
            return Response(status_code=503, headers=headers)
        p = request.query_params
        try:
            hours = int(p.get("hours", "24"))
            page = int(p.get("page", "0"))
            if hours not in (1, 24, 168, 720) or not 0 <= page <= 1000000:
                raise ValueError
        except ValueError:
            return Response(status_code=400)
        report = await asyncio.to_thread(
            _report,
            snapshot,
            hours,
            p.get("model", ""),
            p.get("status", ""),
            page,
            p.get("q", "")[:32],
            p.get("app", ""),
            p.get("agent", ""),
            p.get("api", ""),
        )
        return JSONResponse(report, headers=headers)

    return Starlette(
        routes=[Route(path, serve, methods=["GET"]) for path in [*assets, "/data"]],
        lifespan=_lifespan,
    )


if __name__ == "__main__":
    import uvicorn

    os.umask(0o077)
    uvicorn.run(
        create_app(**json.loads((ROOT / "owner.json").read_text())),
        host="127.0.0.1",
        port=18789,
        access_log=False,
        proxy_headers=False,
        limit_concurrency=16,
    )
