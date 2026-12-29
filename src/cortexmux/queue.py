"""Local metadata-only admission for one physical inference slot per group."""

from __future__ import annotations

import asyncio
import hashlib
import os
import random
import sqlite3
import time
from collections.abc import Awaitable, Callable, Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Literal, TypeVar
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt, PositiveFloat, PositiveInt

from cortexmux.core.exceptions import (
    CortexMuxError,
    InferenceInterruptedError,
    ProviderCapacityError,
    ProviderInsufficientMemoryError,
    ProviderQueueFullError,
    ProviderQueueTimeoutError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)

T = TypeVar("T")
_DAY = 86400


class InferenceAttempt(BaseModel):
    """Metadata for a local pre-transport audit or suspension check."""

    model_config = ConfigDict(frozen=True)
    queue_id: str
    attempt_id: str
    number: PositiveInt
    group_hash: str
    model_hash: str


AttemptGuard = Callable[[InferenceAttempt], Awaitable[None]]


class MemoryObservation(BaseModel):
    """External model-specific capacity estimate in bytes at a Unix timestamp."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, frozen=True)
    observed_at: PositiveFloat
    ceiling: PositiveInt
    current: NonNegativeInt
    weights: NonNegativeInt
    resident: bool
    additional_kv: NonNegativeInt
    prefill: NonNegativeInt
    margin: NonNegativeInt

    @property
    def projected(self) -> int:
        """Count only incremental allocations above current process usage."""
        return (
            self.current
            + (0 if self.resident else self.weights)
            + self.additional_kv
            + self.prefill
            + self.margin
        )


class MemoryBudget(BaseModel):
    """Incremental byte estimates for a single model and workload."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    weights: PositiveInt
    additional_kv: NonNegativeInt
    prefill: NonNegativeInt
    margin: NonNegativeInt


class ServerSnapshot(BaseModel):
    """Content-free observations from one server poll."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    activity: Literal["unknown", "idle", "inference", "loading", "both"] = "unknown"
    memory: dict[str, MemoryObservation] = Field(default_factory=dict)


CapacityProbe = Callable[[], Awaitable[ServerSnapshot | dict[str, MemoryObservation]]]


class QueueConfig(BaseModel):
    """Opt in by supplying this section on a provider."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, frozen=True)
    path: Path = Path("~/.local/share/cortexmux/inference.sqlite3")
    resource_group: str | None = Field(None, min_length=1)
    aliases: dict[str, str] = Field(default_factory=dict)
    activity_policy: Literal["off", "wait", "recover"] = "off"
    stats_probe_budgets: dict[str, MemoryBudget] = Field(default_factory=dict, max_length=128)
    priority: Literal["interactive", "normal", "background"] = "normal"
    strategy: Literal["fifo", "model_affinity"] = "model_affinity"
    max_queue_size: PositiveInt = 500
    max_batch: PositiveInt = 8
    session_seconds: PositiveFloat = 60
    aging_seconds: PositiveFloat = 30
    lease_seconds: float = Field(60, ge=1)
    queue_timeout: PositiveFloat = 300
    total_timeout: PositiveFloat = 600
    delays: tuple[PositiveFloat, ...] = Field((15, 60), max_length=10)
    jitter: float = Field(0.2, ge=0, lt=1)


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


_SCHEMA = (
    "CREATE TABLE groups_(g PRIMARY KEY,policy,last,streak,since)",
    "CREATE TABLE jobs(id TEXT UNIQUE,g,m,p,entered,deadline,ready,attempt,token,lease)",
    "CREATE INDEX waiting ON jobs(g,ready)",
    "CREATE UNIQUE INDEX slot ON jobs(g) WHERE token IS NOT NULL",
    "CREATE TABLE cooldown(g,m,until,PRIMARY KEY(g,m))",
    "CREATE TABLE events(g,id,m,p,at,event,attempt,token)",
    "CREATE INDEX history ON events(g,at)",
)


class SQLiteQueue:
    """Atomic SQLite transitions. A non-null token fences each admission."""

    def __init__(self, config: QueueConfig, endpoint: str) -> None:
        self.c = config
        self.path = config.path.expanduser().absolute()
        self.g = _hash(config.resource_group or endpoint)
        exclude = {"path", "resource_group", "priority", "queue_timeout", "total_timeout"}
        if config.activity_policy == "off":
            exclude.add("activity_policy")
        if not config.stats_probe_budgets:
            exclude.add("stats_probe_budgets")
        self.policy = _hash(config.model_dump_json(exclude=exclude))

    @contextmanager
    def _transaction(self, *, maintain: bool = False) -> Iterator[sqlite3.Connection]:
        try:
            import fcntl

            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            flags = os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW
            # Serialize WAL opening and last-connection cleanup across local clients.
            with os.fdopen(os.open(str(self.path) + ".lock", flags, 0o600), "r+b") as lock:
                deadline = time.monotonic() + 2
                while True:
                    try:
                        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        if time.monotonic() >= deadline:
                            raise ProviderCapacityError("Local queue busy.") from None
                        time.sleep(random.uniform(0.002, 0.012))
                try:
                    fd = os.open(self.path, flags | os.O_EXCL, 0o600)
                except FileExistsError:
                    if self.path.is_symlink() or self.path.stat().st_mode & 0o077:
                        raise ProviderCapacityError(
                            "Queue requires private file permissions."
                        ) from None
                else:
                    os.close(fd)
                with closing(sqlite3.connect(self.path, timeout=2)) as db:
                    db.row_factory = sqlite3.Row
                    if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                        raise ProviderCapacityError("WAL unavailable.")
                    db.execute("BEGIN IMMEDIATE")
                    version = db.execute("PRAGMA user_version").fetchone()[0]
                    if version in (0, 1):
                        tables = {
                            row[0]
                            for row in db.execute(
                                "SELECT name FROM sqlite_master WHERE type='table'"
                            )
                        }
                        expected = {"groups_", "jobs", "cooldown", "events"} if version else set()
                        if tables != expected:
                            raise ProviderCapacityError("Expected a dedicated queue database.")
                    if version == 0:
                        for sql in _SCHEMA:
                            db.execute(sql)
                        db.execute("PRAGMA user_version=1")
                    if version in (0, 1):
                        db.execute("""CREATE TABLE observations(
                            g,m,observed,blocked,resident,PRIMARY KEY(g,m))""")
                        db.execute("PRAGMA user_version=2")
                    if version in (0, 1, 2):
                        db.execute("CREATE TABLE probes(g PRIMARY KEY,owner,started,finished)")
                        db.execute("PRAGMA user_version=3")
                    elif version != 3:
                        raise ProviderCapacityError("Unsupported queue version.")
                    db.execute(
                        "INSERT OR IGNORE INTO groups_ VALUES(?,?,NULL,0,0)", (self.g, self.policy)
                    )
                    if (
                        db.execute("SELECT policy FROM groups_ WHERE g=?", (self.g,)).fetchone()[0]
                        != self.policy
                    ):
                        raise ProviderCapacityError("Incompatible group policy.")
                    if self.c.activity_policy != "off":
                        db.execute("""CREATE TABLE IF NOT EXISTS activity(
                            g PRIMARY KEY, observed REAL, state TEXT, token TEXT)""")
                    if maintain:
                        self._maintain(db)
                    yield db
                    db.commit()

        except (sqlite3.Error, OSError, ImportError) as exc:
            raise ProviderCapacityError("Local queue unavailable.") from exc

    @staticmethod
    def _maintain(db: sqlite3.Connection) -> None:
        """Sweep the entire file under its POSIX lock. VACUUM requires autocommit."""
        db.execute("""CREATE TABLE IF NOT EXISTS maintenance(
            id INTEGER PRIMARY KEY CHECK(id=1), last_run REAL, purged INTEGER,
            quarantined INTEGER, compaction TEXT, last_vacuum REAL)""")
        db.execute("INSERT OR IGNORE INTO maintenance(id) VALUES(1)")
        state = db.execute("SELECT * FROM maintenance").fetchone()
        now = time.time()
        due = state["last_run"] is None or not 0 <= now - state["last_run"] < _DAY
        if due:
            stale = db.execute(
                """SELECT id,g FROM jobs WHERE token IS NULL AND
                (deadline<=? OR lease<=?)""",
                (now, now),
            ).fetchall()
            expired = db.execute(
                """SELECT id,g FROM jobs WHERE token IS NOT NULL
                AND lease>0 AND lease<=?""",
                (now,),
            ).fetchall()
            for row in stale:
                SQLiteQueue._log(db, row["g"], row["id"], "queue_expired")
            for row in expired:
                SQLiteQueue._log(db, row["g"], row["id"], "lease_quarantined")
            # A wall-clock correction must never reactivate an expired reservation.
            db.execute("UPDATE jobs SET lease=0 WHERE token IS NOT NULL AND lease<=?", (now,))
            quarantined = db.execute(
                "SELECT count(*) FROM jobs WHERE token IS NOT NULL AND lease=0"
            ).fetchone()[0]
            before = db.total_changes
            db.execute(
                "DELETE FROM jobs WHERE token IS NULL AND (deadline<=? OR lease<=?)", (now, now)
            )
            db.execute("DELETE FROM observations WHERE observed<=?", (now - 5,))
            db.execute("DELETE FROM probes WHERE started<=?", (now - 5,))
            if db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='activity'"
            ).fetchone():
                db.execute("DELETE FROM activity WHERE observed<=?", (now - 12,))
            db.execute("DELETE FROM cooldown WHERE until<=?", (now,))
            db.execute(
                """DELETE FROM events WHERE at<? AND NOT EXISTS
                (SELECT 1 FROM jobs WHERE jobs.id=events.id)""",
                (now - 30 * _DAY,),
            )
            db.execute(
                """UPDATE maintenance SET last_run=?,purged=?,quarantined=?,
                compaction='skipped'""",
                (now, db.total_changes - before, quarantined),
            )
        elif state["compaction"] != "pending":
            return

        free = db.execute("PRAGMA freelist_count").fetchone()[0]
        pages = db.execute("PRAGMA page_count").fetchone()[0]
        size = db.execute("PRAGMA page_size").fetchone()[0]
        if free * size < 1024 * 1024 or free * 4 < pages:
            db.execute("UPDATE maintenance SET compaction='skipped'")
            return
        if db.execute("SELECT 1 FROM jobs LIMIT 1").fetchone():
            db.execute("UPDATE maintenance SET compaction='pending'")
            return
        db.execute("UPDATE maintenance SET compaction='incomplete'")
        db.commit()
        try:
            db.execute("VACUUM")
        except sqlite3.OperationalError:
            # Compaction is optional. Do not retry on every request.
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE maintenance SET compaction='failed'")
        else:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "UPDATE maintenance SET compaction='completed',last_vacuum=?", (time.time(),)
            )

    def _event(self, db: sqlite3.Connection, key: str, name: str) -> None:
        self._log(db, self.g, key, name)

    @staticmethod
    def _log(db: sqlite3.Connection, group: str, key: str, name: str) -> None:
        db.execute(
            """INSERT INTO events SELECT g,id,m,p,?,?,attempt,token FROM jobs
                    WHERE id=? AND g=?""",
            (time.time(), name, key, group),
        )
        db.execute(
            """DELETE FROM events WHERE g=? AND rowid <=
          (SELECT rowid FROM events WHERE g=? ORDER BY rowid DESC LIMIT 1 OFFSET 5000)""",
            (group, group),
        )

    def inspect(self) -> dict[str, list[dict[str, object]]]:
        """Read a bounded group snapshot off the event loop."""
        with self._transaction() as db:
            return {
                table: [
                    dict(r)
                    for r in db.execute(
                        f"SELECT * FROM {table} WHERE g=? ORDER BY rowid", (self.g,)
                    )
                ]
                for table in ("jobs", "events", "cooldown")
            }

    def observe(self, model: str, sample: MemoryObservation) -> None:
        """Share a fresh local capacity signal without saving raw telemetry."""
        with self._transaction() as db:
            self._record_sample(db, model, sample)

    def _record_sample(self, db: sqlite3.Connection, model: str, sample: MemoryObservation) -> None:
        now = time.time()
        if not 0 <= now - sample.observed_at < 5:
            return
        identity = _hash(self.c.aliases.get(model, model))
        db.execute("DELETE FROM observations WHERE g=? AND observed<=?", (self.g, now - 5))
        db.execute(
            """INSERT INTO observations VALUES(?,?,?,?,?)
            ON CONFLICT(g,m) DO UPDATE SET observed=excluded.observed,
            blocked=excluded.blocked,resident=excluded.resident
            WHERE excluded.observed>observations.observed""",
            (
                self.g,
                identity,
                sample.observed_at,
                sample.projected > sample.ceiling,
                sample.resident,
            ),
        )

    def _finish_probe(
        self, key: str, result: ServerSnapshot | dict[str, MemoryObservation]
    ) -> None:
        snapshot = result if isinstance(result, ServerSnapshot) else ServerSnapshot(memory=result)
        with self._transaction() as db:
            probe = db.execute(
                "SELECT started FROM probes WHERE g=? AND owner=? AND finished=0", (self.g, key)
            ).fetchone()
            if not probe:
                return
            started = probe[0]
            db.execute("UPDATE probes SET finished=1 WHERE g=?", (self.g,))
            if not 0 <= time.time() - started < 1:
                snapshot = ServerSnapshot()
            for model, sample in snapshot.memory.items():
                self._record_sample(db, model, sample)
            monitored = self.c.activity_policy != "off"
            valid = snapshot.activity != "unknown" if monitored else bool(snapshot.memory)
            self._event(db, key, "probe_completed" if valid else "probe_unavailable")
            if monitored:
                self._record_activity(db, key, started, snapshot.activity)

    def _record_activity(
        self, db: sqlite3.Connection, key: str, started: float, state: str
    ) -> None:
        # Only a reservation already expired when this probe began can be reconciled.
        expired = db.execute(
            "SELECT id,token FROM jobs WHERE g=? AND token IS NOT NULL AND lease<=?",
            (self.g, started),
        ).fetchone()
        token = expired["token"] if expired else None
        previous = db.execute("SELECT * FROM activity WHERE g=?", (self.g,)).fetchone()
        if state in ("loading", "both"):
            self._event(db, key, "external_loading_detected" if not expired else "server_loading")
        if state in ("inference", "both"):
            self._event(
                db, key, "external_inference_detected" if not expired else "server_inference"
            )
        # A load can temporarily block the dashboard. Keep waiting for fresh
        # idle evidence without admitting work or extending the queue deadline.
        if (
            state == "unknown"
            and self.c.activity_policy == "wait"
            and previous
            and previous["state"] in ("loading", "both", "loading_unconfirmed")
            and 0 <= started - previous["observed"] <= 5
        ):
            state = "loading_unconfirmed"
        if expired and state == "idle" and self.c.activity_policy == "recover":
            if (
                previous
                and previous["token"] == token
                and previous["state"] == "idle"
                and 5 <= started - previous["observed"] < 12
            ):
                self._event(db, expired["id"], "lease_recovered")
                db.execute(
                    "DELETE FROM jobs WHERE g=? AND token=? AND lease<=?", (self.g, token, started)
                )
                token = None
            else:
                self._event(db, expired["id"], "idle_confirmation_pending")
        db.execute(
            "INSERT OR REPLACE INTO activity VALUES(?,?,?,?)", (self.g, started, state, token)
        )

    def recover(self, token: str) -> None:
        """Release only an expired attempt after independently confirming server idle."""
        with self._transaction() as db:
            row = db.execute(
                "SELECT id FROM jobs WHERE g=? AND token=? AND lease<=?",
                (self.g, token, time.time()),
            ).fetchone()
            if not row:
                raise ProviderCapacityError("No matching expired lease.")
            if self.c.activity_policy != "off":
                db.execute("DELETE FROM activity WHERE g=?", (self.g,))
                db.execute("DELETE FROM probes WHERE g=?", (self.g,))
            self._event(db, row[0], "lease_recovered")
            db.execute("DELETE FROM jobs WHERE g=? AND token=?", (self.g, token))

    def _enter(self, key: str, model: str, deadline: float) -> None:
        with self._transaction(maintain=True) as db:
            now = time.time()
            for row in db.execute(
                """SELECT id FROM jobs WHERE g=? AND token IS NULL AND (deadline<=? OR lease<=?)""",
                (self.g, now, now),
            ).fetchall():
                self._event(db, row[0], "queue_expired")
                db.execute("DELETE FROM jobs WHERE id=?", (row[0],))
            if (
                db.execute(
                    """SELECT count(*) FROM jobs WHERE g=? AND NOT
                   (? AND token IS NOT NULL AND lease<=?)""",
                    (self.g, self.c.activity_policy == "recover", now),
                ).fetchone()[0]
                >= self.c.max_queue_size
            ):
                raise ProviderQueueFullError("Queue full.")
            p = ("interactive", "normal", "background").index(self.c.priority)
            db.execute(
                "INSERT INTO jobs VALUES(?,?,?,?,?,?,0,0,NULL,?)",
                (
                    key,
                    self.g,
                    _hash(self.c.aliases.get(model, model)),
                    p,
                    now,
                    deadline,
                    now + self.c.lease_seconds,
                ),
            )
            self._event(db, key, "queue_entered")

    def _claim(self, key: str, probe: bool = False) -> str | None:
        with self._transaction() as db:
            now = time.time()
            g = self.g
            owner = db.execute(
                "SELECT lease,deadline FROM jobs WHERE g=? AND id=? AND token IS NULL", (g, key)
            ).fetchone()
            if not owner or owner[1] <= now or (owner[0] is not None and owner[0] <= now):
                raise ProviderQueueTimeoutError("Waiting lease expired.")
            if owner[0] is None or owner[0] - now < self.c.lease_seconds / 2:
                db.execute("UPDATE jobs SET lease=? WHERE id=?", (now + self.c.lease_seconds, key))
            active = db.execute(
                "SELECT lease FROM jobs WHERE g=? AND token IS NOT NULL", (g,)
            ).fetchone()
            monitored = self.c.activity_policy != "off"
            if active and active[0] > now:
                return None
            if active and self.c.activity_policy != "recover":
                raise ProviderCapacityError("Expired lease requires reconciliation.")
            if monitored and not probe:
                raise ProviderCapacityError("Server activity probe required.")
            if probe:
                previous = db.execute(
                    "SELECT started,finished FROM probes WHERE g=?", (g,)
                ).fetchone()
                interval = 5 if active or not monitored else 1
                if not previous or not 0 <= now - previous[0] < interval:
                    if monitored and previous and not previous[1]:
                        db.execute("DELETE FROM activity WHERE g=?", (g,))
                    db.execute("INSERT OR REPLACE INTO probes VALUES(?,?,?,0)", (g, key, now))
                    self._event(db, key, "probe_started")
                    return ""  # An empty token schedules a probe without taking the slot.
                if not previous[1] and now - previous[0] < 1:
                    return None
                if monitored:
                    activity = db.execute(
                        "SELECT state FROM activity WHERE g=? AND observed=?", (g, previous[0])
                    ).fetchone()
                    if not activity or activity[0] == "unknown":
                        raise ProviderCapacityError("Server activity could not be confirmed.")
                    if active or activity[0] != "idle":
                        return None
            db.execute("DELETE FROM cooldown WHERE g=? AND until<=?", (g, now))
            samples = {
                r["m"]: r
                for r in db.execute(
                    "SELECT * FROM observations WHERE g=? AND observed>? AND observed<=?",
                    (g, now - 5, now),
                )
            }
            rows = db.execute(
                """SELECT j.*,j.rowid FROM jobs j LEFT JOIN cooldown c
                ON j.g=c.g AND j.m=c.m WHERE j.g=? AND ready<=? AND deadline>?
                AND (lease IS NULL OR lease>?) AND c.until IS NULL ORDER BY j.rowid""",
                (g, now, now, now),
            ).fetchall()
            eligible = []
            for row in rows:
                sample = samples.get(row["m"])
                # Bound even continuously refreshed pessimistic forecasts.
                if (
                    sample
                    and sample["blocked"]
                    and now - row["entered"] < min(15, (row["deadline"] - row["entered"]) / 2)
                ):
                    if (
                        row["id"] == key
                        and not db.execute(
                            "SELECT 1 FROM events WHERE g=? AND id=? AND event='capacity_deferred'",
                            (g, key),
                        ).fetchone()
                    ):
                        self._event(db, key, "capacity_deferred")
                    continue
                eligible.append(row)
            if not eligible:
                return None
            state = db.execute("SELECT * FROM groups_ WHERE g=?", (g,)).fetchone()
            last = state["last"]
            affinity = self.c.strategy == "model_affinity"
            capped = (
                state["streak"] >= self.c.max_batch
                or now - state["since"] >= self.c.session_seconds
            )

            def rank(r: sqlite3.Row) -> tuple[int, bool]:
                age = int((now - r["entered"]) / self.c.aging_seconds)
                sample = samples.get(r["m"])
                preferred = bool(sample["resident"]) if sample else r["m"] == last
                return r["p"] - age, affinity and ((r["m"] == last) if capped else not preferred)

            winner = min(eligible, key=rank)
            if winner["id"] != key:
                return None
            if monitored:
                # A pre-dispatch observation cannot authorize a second call or a recovery.
                db.execute("DELETE FROM activity WHERE g=?", (g,))
                db.execute("DELETE FROM probes WHERE g=?", (g,))
            token = uuid4().hex
            db.execute(
                "UPDATE jobs SET token=?,attempt=attempt+1,lease=? WHERE id=?",
                (token, now + self.c.lease_seconds, key),
            )
            if last and last != winner["m"]:
                self._event(db, key, "model_switch_requested")
            self._event(db, key, "queue_admitted")

            return token

    def _transition(self, key: str, token: str, event: str, delay: float = 0) -> None:
        with self._transaction() as db:
            now = time.time()
            row = db.execute(
                "SELECT m,deadline FROM jobs WHERE id=? AND g=? AND token=? AND lease>?",
                (key, self.g, token, now),
            ).fetchone()
            if not row:
                raise ProviderCapacityError("Lost inference lease.")
            if event == "inference_started":
                if now >= row["deadline"]:
                    raise ProviderQueueTimeoutError("Admission expired before dispatch.")
                self._event(db, key, event)
                return
            if event == "heartbeat":
                db.execute("UPDATE jobs SET lease=? WHERE id=?", (now + self.c.lease_seconds, key))
                return
            self._event(db, key, event)
            if event == "inference_completed":
                db.execute(
                    """UPDATE groups_ SET streak=CASE WHEN last=? THEN streak+1 ELSE 1 END,
                  since=CASE WHEN last=? THEN since ELSE ? END,last=? WHERE g=?""",
                    (row[0], row[0], now, row[0], self.g),
                )
            if event == "uncertain":
                db.execute("UPDATE jobs SET lease=0 WHERE id=?", (key,))
                return
            if event == "memory_pressure_detected":
                self._event(db, key, "inference_failed")
                if self.c.delays:
                    db.execute(
                        "INSERT OR REPLACE INTO cooldown VALUES(?,?,?)",
                        (self.g, row[0], now + (delay or self.c.delays[-1])),
                    )
                if delay:
                    self._event(db, key, "capacity_deferred")
                    self._event(db, key, "retry_scheduled")
                    db.execute(
                        "UPDATE jobs SET token=NULL,lease=?,ready=? WHERE id=?",
                        (now + self.c.lease_seconds, now + delay, key),
                    )
                    return
            db.execute("DELETE FROM jobs WHERE id=?", (key,))

    def _withdraw(self, key: str, reason: str) -> None:
        with self._transaction(maintain=True) as db:
            if db.execute("SELECT 1 FROM jobs WHERE id=? AND token IS NULL", (key,)).fetchone():
                self._event(db, key, reason)
                db.execute("DELETE FROM jobs WHERE id=?", (key,))

    async def _heartbeat(self, key: str, token: str) -> None:
        while True:
            await asyncio.sleep(self.c.lease_seconds / 3)
            await asyncio.to_thread(self._transition, key, token, "heartbeat")

    async def run(
        self,
        model: str,
        call: Callable[[], Awaitable[T]],
        *,
        retry: bool = True,
        before_attempt: AttemptGuard | None = None,
        probe: CapacityProbe | None = None,
        queue_timeout: float | None = None,
        inference_timeout: float | None = None,
    ) -> T:
        """Execute in the owner, replaying only explicit pre-generation refusals."""
        key = uuid4().hex
        c = self.c
        start = time.monotonic()
        limit = min(c.queue_timeout, c.total_timeout)
        if queue_timeout is not None:
            limit = min(limit, queue_timeout)
        count = 0
        withdrawal = "queue_cancelled"
        entering = asyncio.create_task(
            asyncio.to_thread(self._enter, key, model, time.time() + limit)
        )
        try:
            try:
                await asyncio.shield(entering)
            except asyncio.CancelledError:
                await entering
                raise
            while True:
                if time.monotonic() - start >= limit:
                    raise ProviderQueueTimeoutError("Queue deadline expired.")
                claiming = asyncio.create_task(
                    asyncio.to_thread(self._claim, key, probe is not None)
                )
                try:
                    token = await asyncio.shield(claiming)
                except asyncio.CancelledError:
                    token = await claiming
                    if token:
                        await asyncio.to_thread(self._transition, key, token, "queue_cancelled")
                    raise
                if token == "" and probe is not None:
                    samples: ServerSnapshot | dict[str, MemoryObservation] = {}
                    try:
                        async with asyncio.timeout(
                            min(0.8, c.lease_seconds / 3, limit - time.monotonic() + start)
                        ):
                            samples = await probe()
                    except TimeoutError:
                        pass
                    await asyncio.to_thread(self._finish_probe, key, samples)
                    continue
                if token is None:
                    await asyncio.sleep(
                        min(random.uniform(0.06, 0.14), max(0.0, limit - time.monotonic() + start))
                    )
                    continue
                if time.monotonic() - start >= limit:
                    await asyncio.to_thread(self._transition, key, token, "queue_expired")
                    raise ProviderQueueTimeoutError("Queue deadline expired.")
                beat = asyncio.create_task(self._heartbeat(key, token))
                event = "queue_cancelled"
                delay = 0.0
                try:
                    if before_attempt is not None:
                        attempt = InferenceAttempt(
                            queue_id=key,
                            attempt_id=token,
                            number=count + 1,
                            group_hash=self.g,
                            model_hash=_hash(c.aliases.get(model, model)),
                        )
                        try:
                            async with asyncio.timeout(limit - (time.monotonic() - start)):
                                await before_attempt(attempt)
                        except TimeoutError:
                            event = "queue_expired"
                            raise ProviderQueueTimeoutError("Attempt guard timed out.") from None
                        except Exception as exc:
                            raise ProviderCapacityError("Attempt blocked by guard.") from exc
                    await asyncio.to_thread(self._transition, key, token, "inference_started")
                    if time.monotonic() - start >= limit:
                        event = "queue_expired"
                        raise ProviderQueueTimeoutError("Queue deadline expired.")
                    count += 1
                    event = "uncertain"
                    remaining = c.total_timeout - (time.monotonic() - start)
                    if inference_timeout is not None:
                        remaining = min(remaining, inference_timeout)
                    async with asyncio.timeout(remaining):
                        result = await call()
                    event = "inference_completed"
                    return result
                except ProviderInsufficientMemoryError:
                    event = "memory_pressure_detected"
                    if not retry or count > len(c.delays):
                        raise
                    delay = c.delays[count - 1] * random.uniform(1 - c.jitter, 1 + c.jitter)
                except (
                    InferenceInterruptedError,
                    ProviderQueueTimeoutError,
                    ProviderTimeoutError,
                    ProviderUnavailableError,
                ):
                    raise
                except CortexMuxError:
                    event = "inference_failed"
                    raise
                except TimeoutError:
                    if inference_timeout is not None:
                        raise ProviderTimeoutError("Inference deadline expired.") from None
                    raise ProviderQueueTimeoutError("Global deadline expired.") from None
                finally:
                    beat.cancel()
                    await asyncio.gather(beat, return_exceptions=True)
                    if not beat.cancelled() and beat.exception() is not None:
                        await asyncio.to_thread(self._transition, key, token, "uncertain")
                        raise ProviderCapacityError("Lease renewal failed.") from beat.exception()
                    await asyncio.to_thread(self._transition, key, token, event, delay)
        except CortexMuxError as error:
            if isinstance(error, ProviderQueueTimeoutError):
                withdrawal = "queue_expired"
            error.context.update(queue_id=key, attempts=count)
            raise
        finally:
            await asyncio.to_thread(self._withdraw, key, withdrawal)
