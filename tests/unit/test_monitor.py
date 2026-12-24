"""Offline checks for the Studio observer."""

import asyncio
import sqlite3
import time
from pathlib import Path

import httpx

from tools.monitor.app import Archive, create_app


def test_observer(tmp_path: Path) -> None:
    source = tmp_path / "queue"
    target = tmp_path / "history"
    db = sqlite3.connect(source)
    db.executescript("""CREATE TABLE events(id,m,at,event,attempt,token);
    CREATE TABLE jobs(id,m,entered,attempt,token,lease);""")
    now = time.time()
    db.executemany(
        "INSERT INTO events VALUES('abc','hash',?,?,1,'private')",
        [(now - 10, "queue_entered"), (now - 8, "queue_admitted"), (now - 7, "inference_started")],
    )
    db.execute("INSERT INTO jobs VALUES('abc','hash',?,1,'private',?)", (now - 10, now + 20))
    db.commit()
    obs = Archive(source, target, {"hash": "nano"})
    rows, live = obs.refresh(now)
    assert live[0]["status"] == "active"
    assert obs.refresh(now + 21)[1][0]["status"] == "quarantine"
    db.execute("DELETE FROM jobs")
    db.execute(
        "INSERT INTO events VALUES('abc','hash',?,'inference_completed',1,'private')", (now,)
    )
    db.commit()
    rows, live = obs.refresh(now)
    assert len(rows) == 1 and rows[0]["status"] == "ok" and not live
    assert "private" not in repr(rows) and b"private" not in target.read_bytes()
    db.execute("DELETE FROM events")
    db.commit()
    db.close()
    obs = Archive(source, target, {})
    assert obs.refresh(now)[0] == rows
    assert not obs.refresh(now + 31 * 86400)[0]

    async def check() -> None:
        app = create_app("owner", "studio")
        app.state.snapshot = dict(at=now, rows=rows, live=[], models=["nano"], engine={})
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://studio"
        ) as c:
            assert (await c.get("/data")).status_code == 403
            c.headers["Tailscale-User-Login"] = "other"
            assert (await c.get("/")).status_code == 403
            c.headers["Tailscale-User-Login"] = "owner"
            assert (await c.get("/")).status_code == 200
            assert (await c.get("http://other/data")).status_code == 403
            assert (await c.post("/data")).status_code == 405
            assert (await c.get("/data?hours=10")).status_code == 400
            data = (await c.get("/data?status=ok&model=nano")).json()
            assert data["ok"] == 1 and data["p95"] == 2 and sum(data["bins"]) == 1
            assert (await c.get("/data?q=zzz")).json()["total"] == 0
            app.state.snapshot["at"] -= 60
            assert (await c.get("/data")).status_code == 503

    asyncio.run(check())


def test_usage_stats() -> None:
    from tools.monitor.app import _report

    base = dict(first=99, last=100, model="qwen", status="ok", steps={"queue_entered": 99})
    rows = [dict(base, id=str(i)) for i in range(4)]
    traffic = {
        str(i): dict(
            app="sample-client",
            agent="",
            api="/v1/embeddings",
            terminal="success",
            incoming=3,
            outgoing=None,
        )
        for i in range(2)
    }
    traffic["2"] = dict(
        app="sample-app",
        agent="worker-a",
        api="/v1/chat/completions",
        incoming=0,
        outgoing=7,
        terminal="success",
    )
    s = dict(rows=rows, live=[rows[2]], engine={}, models=[], at=101, traffic=traffic)
    result = _report(s, 1, "", "", 0, "")
    assert result["live"][0]["agent"] == "worker-a"
    assert result["unattributed"] == 1
    chat, emb = result["stats"]
    assert chat["n_incoming"] == 1 and chat["incoming"] == 0 and chat["outgoing"] == 7
    assert emb["calls"] == 2 and emb["incoming"] == 6 and emb["n_outgoing"] == 0
    assert _report(s, 1, "", "", 0, "", agent="worker-a")["total"] == 1
    assert _report(s, 1, "", "", 0, "", app="sample-client")["total"] == 2


def test_pending_and_terminal_usage(tmp_path: Path) -> None:
    from cortexmux.traffic import Traffic
    from tools.monitor.app import _traffic

    async def check() -> None:
        target = tmp_path / "calls.sqlite3"
        writer = Traffic(target)
        call = writer.begin(
            {"x-cortexmux-app": "sample-app", "x-cortexmux-agent": "worker-b"},
            "/v1/structured",
            "nano",
        )
        call.enter("job")
        writer._write(writer.buffer.get_nowait())
        live = _traffic(target, time.time())["job"]
        assert (
            live["terminal"] == "pending"
            and live["agent"] == "worker-b"
            and live["incoming"] is None
        )
        call.finish(
            "success", {"usage": {"input_tokens": 23, "output_tokens": 5, "total_tokens": 28}}
        )
        call.finish(
            "success", {"usage": {"input_tokens": 23, "output_tokens": 5, "total_tokens": 28}}
        )
        await writer.buffer.put(None)
        await writer.run()
        data = _traffic(target, time.time())
        assert len(data) == 1 and data["job"]["incoming"] == 23 and data["job"]["outgoing"] == 5
        assert (
            writer.begin(
                {"x-cortexmux-agent": "secret\\nwrong"}, "/v1/embeddings", "embedding"
            ).agent
            == ""
        )
        failing = Traffic(tmp_path / "missing" / "db")
        failing.begin({}, "/v1/chat/completions", "nano").enter("other")
        await failing.buffer.put(None)
        await failing.run()

    asyncio.run(check())
