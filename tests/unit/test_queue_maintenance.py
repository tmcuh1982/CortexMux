"""Daily maintenance on private SQLite files."""

from pathlib import Path

import pytest

from cortexmux.core.exceptions import ProviderCapacityError
from cortexmux.queue import QueueConfig, SQLiteQueue

DAY = 86400


def test_daily_file_sweep(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    now = 100 * DAY
    monkeypatch.setattr("cortexmux.queue.time.time", lambda: now)
    config = QueueConfig(path=tmp_path / "q")
    idle = SQLiteQueue(config, "idle")
    busy = SQLiteQueue(config, "busy")
    caller = SQLiteQueue(config, "caller")
    idle._enter("stale", "a", now + 20)
    busy._enter("unknown", "b", now + 20)
    token = busy._claim("unknown")
    assert token
    busy._transition("unknown", token, "inference_started")
    with idle._transaction() as db:
        db.execute("INSERT INTO observations VALUES(?,?,?,?,?)", (idle.g, "m", now, 0, 1))
        db.execute("INSERT INTO cooldown VALUES(?,?,?)", (idle.g, "m", now + 10))
        db.execute("INSERT INTO probes VALUES(?,?,?,?)", (idle.g, "stale", now, 1))
        db.execute(
            "INSERT INTO events VALUES(?,?,?,?,?,?,?,?)",
            (idle.g, "old", "m", 1, now - 31 * DAY, "queue_entered", 0, None),
        )
        db.execute("UPDATE events SET at=? WHERE id='unknown'", (now - 31 * DAY,))
    now += DAY - 1
    caller._enter("other", "m", now + 100)
    assert idle.inspect()["jobs"]
    now += 1
    caller._enter("new", "m", now + 100)
    assert not idle.inspect()["jobs"]
    assert [r["event"] for r in idle.inspect()["events"]] == ["queue_entered", "queue_expired"]
    assert busy.inspect()["jobs"][0]["lease"] == 0
    assert [r["event"] for r in busy.inspect()["events"]][-2:] == [
        "inference_started",
        "lease_quarantined",
    ]
    with caller._transaction() as db:
        for table in ("cooldown", "observations", "probes"):
            assert not db.execute(f"SELECT 1 FROM {table}").fetchall()
        row = db.execute("SELECT * FROM maintenance").fetchone()
        assert (row["last_run"], row["purged"], row["quarantined"]) == (now, 5, 1)
    with pytest.raises(ProviderCapacityError):
        busy._transition("unknown", token, "inference_completed")
    busy.recover(token)
    assert not busy.inspect()["jobs"]


def test_vacuum_waits_for_idle_file(tmp_path: Path) -> None:
    config = QueueConfig(path=tmp_path / "q")
    a, b = SQLiteQueue(config, "a"), SQLiteQueue(config, "b")
    a._enter("first", "m", 1e11)
    token = a._claim("first")
    assert token
    with a._transaction() as db:
        assert db.execute("SELECT compaction FROM maintenance").fetchone()[0] == "skipped"
        db.execute("CREATE TABLE padding(data BLOB)")
        db.execute("INSERT INTO padding VALUES(zeroblob(2097152))")
        db.execute("DROP TABLE padding")
        db.execute("UPDATE maintenance SET last_run=0")
    original = a.path.stat().st_size
    b._enter("second", "m", 1e11)
    b._withdraw("second", "queue_cancelled")
    with a._transaction() as db:
        assert db.execute("SELECT compaction FROM maintenance").fetchone()[0] == "pending"
    a._transition("first", token, "inference_completed")
    a._withdraw("first", "queue_cancelled")
    assert a.path.stat().st_size < original / 2
    with a._transaction() as db:
        row = db.execute("SELECT * FROM maintenance").fetchone()
        assert row["compaction"] == "completed" and row["last_vacuum"]
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert a.inspect()["events"][-1]["event"] == "inference_completed"
