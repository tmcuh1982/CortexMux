"""Read-only, content-free local queue diagnostics."""

from __future__ import annotations

import json
import math
import sqlite3
import time
from collections import Counter
from contextlib import closing
from pathlib import Path
from typing import Any

import httpx
import typer

from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import CortexMuxError
from cortexmux.providers.mlx.client import validate_mlx_base_url
from cortexmux.queue import SQLiteQueue

app = typer.Typer(help="Inspect shared local inference queues.", no_args_is_help=True)


@app.callback()
def select(
    ctx: typer.Context, config: Path | None = typer.Option(None), provider: str | None = None
) -> None:
    """Choose a configured MLX resource group."""
    names = ("mlx", "mlx_lm", "mlx_vlm", "omlx")
    if provider is not None and provider not in names:
        raise typer.BadParameter("Choose mlx, mlx_lm, mlx_vlm or omlx.")
    try:
        providers = CortexMuxConfig.load(path=config).providers
        if provider is None:
            configured = [
                name for name in names if getattr(providers, name).coordinator is not None
            ]
            provider = configured[0] if len(configured) == 1 else "mlx"
            if len(configured) > 1 and "mlx" not in configured:
                raise typer.BadParameter("Multiple queues configured. Choose --provider.")
        settings = getattr(providers, provider)
        if settings.coordinator is None:
            raise typer.BadParameter("Coordination is disabled.")
        endpoint = str(httpx.URL(validate_mlx_base_url(settings.base_url)))
        queue = SQLiteQueue(settings.coordinator, "mlx:" + endpoint)
        with closing(sqlite3.connect(queue.path.as_uri() + "?mode=ro", uri=True, timeout=2)) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            ctx.obj = {
                table: [
                    dict(r)
                    for r in db.execute(
                        f"SELECT * FROM {table} WHERE g=? ORDER BY rowid", (queue.g,)
                    )
                ]
                for table in ("jobs", "events", "cooldown")
            }
            ctx.obj["activity_policy"] = settings.coordinator.activity_policy
            if db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='activity'"
            ).fetchone():
                observation = db.execute(
                    "SELECT observed,state,token FROM activity WHERE g=?", (queue.g,)
                ).fetchone()
                if observation:
                    ctx.obj["server_activity"] = {
                        "observed_at": observation["observed"],
                        "state": observation["state"],
                        "idle_confirmation_pending": observation["state"] == "idle"
                        and any(
                            j["token"] and j["token"] == observation["token"]
                            for j in ctx.obj["jobs"]
                        ),
                    }
            if db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='maintenance'"
            ).fetchone():
                info = db.execute("SELECT * FROM maintenance WHERE id=1").fetchone()
                if info:
                    ctx.obj["maintenance"] = dict(info)
    except (sqlite3.Error, CortexMuxError, OSError) as exc:
        raise typer.BadParameter("Cannot read the configured queue.") from exc


@app.command()
def status(ctx: typer.Context) -> None:
    """Count pending, active and quarantined requests."""
    now = time.time()
    jobs = ctx.obj["jobs"]
    typer.echo(
        json.dumps(
            dict(
                waiting=sum(
                    not j["token"]
                    and j["deadline"] > now
                    and (j["lease"] is None or j["lease"] > now)
                    for j in jobs
                ),
                active=sum(j["lease"] > now for j in jobs if j["token"]),
                quarantined=sum(j["lease"] <= now for j in jobs if j["token"]),
                activity_policy=ctx.obj["activity_policy"],
                last_server_observation=ctx.obj.get("server_activity"),
                maintenance=ctx.obj.get("maintenance"),
                cooling_models=sum(c["until"] > now for c in ctx.obj["cooldown"]),
            )
        )
    )


@app.command("list")
def list_jobs(ctx: typer.Context) -> None:
    """Show queue metadata, including expired jobs pending cleanup."""
    typer.echo(json.dumps(ctx.obj["jobs"]))


@app.command()
def inspect(ctx: typer.Context, request_id: str) -> None:
    """Trace one logical queue ID through retained attempts."""
    typer.echo(json.dumps([e for e in ctx.obj["events"] if e["id"] == request_id]))


def _summary(values: list[float]) -> dict[str, float | int | None]:
    values.sort()
    result: dict[str, float | int | None] = {
        "n": len(values),
        "mean": sum(values) / len(values) if values else None,
    }
    for p in (50, 90, 95, 99, 100):
        result[f"p{p}"] = values[math.ceil(p * len(values) / 100) - 1] if values else None
    return result


def _metrics(events: list[dict[str, Any]]) -> dict[str, Any]:
    entered = {}
    started = {}
    waits = []
    transports = []
    totals = []
    for e in events:
        key, at, name = e["id"], e["at"], e["event"]
        if name == "queue_entered":
            entered[key] = at
        if name == "inference_started":
            started[e["token"]] = at
            if key in entered and e["attempt"] == 1:
                waits.append(at - entered[key])
        if (
            name in {"inference_failed", "uncertain", "inference_completed"}
            and e["token"] in started
        ):
            transports.append(at - started[e["token"]])
        if name == "inference_completed" and key in entered:
            totals.append(at - entered[key])
    return {
        "events": Counter(e["event"] for e in events),
        "initial_wait_s": _summary(waits),
        "attempt_s": _summary(transports),
        "successful_total_s": _summary(totals),
    }


@app.command()
def metrics(ctx: typer.Context) -> None:
    """Summarize retained timings by model and priority."""
    events = ctx.obj["events"]
    report = _metrics(events)
    for field in ("m", "p"):
        groups: dict[str, list[dict[str, Any]]] = {}
        for e in events:
            groups.setdefault(str(e[field]), []).append(e)
        report[field] = {k: _metrics(v) for k, v in groups.items()}
    typer.echo(json.dumps(report))
