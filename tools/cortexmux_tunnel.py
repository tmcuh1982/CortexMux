"""Relais local CortexMux. Un flux client utilise exactement un transport SSH."""

import asyncio
import errno
import fcntl
import os
import plistlib
import signal
import tempfile
import time
from collections.abc import Awaitable, Callable
from contextlib import suppress
from pathlib import Path

import httpx

LINKS = ("thunderbolt", "ethernet")
HOME = Path(__file__).resolve().parent


async def healthy(path: Path) -> bool:
    """Check the authenticated contract through one SSH socket."""
    from cortexmux.server import server_token

    if not path.is_socket():
        return False
    try:
        async with (
            asyncio.timeout(15),
            httpx.AsyncClient(
                transport=httpx.AsyncHTTPTransport(uds=str(path), retries=0),
                timeout=14,
                trust_env=False,
                follow_redirects=False,
            ) as client,
        ):
            response = await client.get(
                "http://127.0.0.1:18787/health",
                headers={"Authorization": "Bearer " + server_token()},
            )
            if response.status_code != 200:
                return False
            body = response.json()
            return body.get("status") == "ok" and body.get("contract") == 2
    except (TimeoutError, OSError, httpx.HTTPError, ValueError, AttributeError):
        return False


async def pump(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """Copy bytes in one direction until EOF."""
    while data := await reader.read(65536):
        writer.write(data)
        await writer.drain()
    if writer.can_write_eof():
        writer.write_eof()


class Relay:
    """Select one upstream per accepted stream, before reading client data."""

    def __init__(
        self,
        base: Path,
        sockets: dict[str, Path],
        probe: Callable[[Path], Awaitable[bool]] = healthy,
    ) -> None:
        self.base = base
        self.sockets = sockets
        self.probe = probe
        self.clients = set()
        self.counts = dict.fromkeys(LINKS, 0)
        self.active = dict.fromkeys(LINKS, 0)

    def report(self, last: str) -> None:
        """Atomically publish counters without payloads."""
        # Aucune donnée des flux ni des requêtes dans le fichier de suivi.
        lines = [f"pid {os.getpid()}", f"last {last}"]
        for name in LINKS:
            lines.append(f"{name} total {self.counts[name]} active {self.active[name]}")
        try:
            path = self.base / "status.tmp"
            path.write_text("\n".join(lines) + "\n")
            path.replace(self.base / "status")
        except OSError:
            pass

    async def connect(self) -> tuple[str, asyncio.StreamReader, asyncio.StreamWriter]:
        """Race health checks and open a single upstream."""
        mode = (self.base / "mode").read_text().strip()
        choices = LINKS if mode == "auto" else (mode,) if mode in LINKS else ()
        # Seules les sondes authentifiées sont concurrentes, jamais la charge.
        probes = {link: asyncio.create_task(self.probe(self.sockets[link])) for link in choices}
        try:
            pending = set(probes.values())
            while pending:
                done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                # Prefer Thunderbolt when both are responsive, without waiting
                # for the full timeout on a stalled primary.
                primary = probes.get("thunderbolt")
                backup = probes.get("ethernet")
                if primary in pending and backup in done and backup.result():
                    ready, pending = await asyncio.wait(pending, timeout=0.15)
                    done.update(ready)
                for link, probe in probes.items():
                    if probe in done and probe.result():
                        try:
                            reader, writer = await asyncio.open_unix_connection(self.sockets[link])
                            return link, reader, writer
                        except OSError:
                            continue
        finally:
            for probe in probes.values():
                probe.cancel()
            await asyncio.gather(*probes.values(), return_exceptions=True)
        raise ConnectionError("Aucune liaison validée")

    async def handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        """Forward one client without replay."""
        current = asyncio.current_task()
        self.clients.add(current)
        remote = None
        link = None
        try:
            # Aucun octet du client envoyé avant le choix définitif.
            link, upstream, remote = await self.connect()
            self.counts[link] += 1
            self.active[link] += 1
            self.last = link
            self.report(link)
            async with asyncio.TaskGroup() as group:
                group.create_task(pump(reader, remote))
                group.create_task(pump(upstream, writer))
        except* (OSError, EOFError):
            pass
        finally:
            writer.close()
            if remote is not None:
                remote.close()
                self.active[link] -= 1
                self.report(self.last)
            self.clients.discard(current)


def diagnostic_file(path: Path) -> Path:
    """Locate the private state file for a transport."""
    return HOME / (path.name + ".state")


async def maintain(args: list[str], path: Path) -> None:
    """Restart SSH after exit, retaining only classified diagnostics."""
    while True:
        path.unlink(missing_ok=True)
        process = await asyncio.create_subprocess_exec(
            *args,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            diagnostic_file(path).write_text(f"{int(time.time())} ssh_pid {process.pid} starting\n")
            while process.returncode is None and not path.is_socket():
                await asyncio.sleep(0.1)
            if path.is_socket():
                diagnostic_file(path).write_text(
                    f"{int(time.time())} ssh_pid {process.pid} forwarding\n"
                )
            _, diagnostic = await process.communicate()
            # Ne jamais persister de chemin, adresse ou texte SSH brut.
            reason = next(
                (
                    msg
                    for msg in (
                        "No matching inet address",
                        "bind to interface",
                        "Operation not permitted",
                        "Permission denied",
                        "Host key verification failed",
                        "No route to host",
                        "Connection timed out",
                        "Connection refused",
                        "Cannot assign requested address",
                        "Network is unreachable",
                        "Bad permissions",
                        "Could not resolve hostname",
                        "Address already in use",
                        "No such file or directory",
                    )
                    if msg.lower().encode() in diagnostic.lower()
                ),
                "unknown",
            )
            diagnostic_file(path).write_text(
                f"{int(time.time())} exit {process.returncode} {reason}\n"
            )
        finally:
            if process.returncode is None:
                with suppress(ProcessLookupError):
                    process.terminate()
                await process.wait()
        await asyncio.sleep(2)


async def serve(port: int = 18787) -> None:
    """Supervise both links and drain clients on termination."""
    os.umask(0o077)
    if HOME.stat().st_uid != os.getuid() or HOME.stat().st_mode & 0o077:
        raise PermissionError("Répertoire privé requis")
    lock = (HOME / "relay.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    stop = asyncio.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    with tempfile.TemporaryDirectory(dir=HOME, prefix="s") as folder:
        paths = {name: Path(folder) / name for name in LINKS}
        relay = Relay(HOME, paths)
        config = plistlib.loads((HOME / "links.plist").read_bytes())
        async with asyncio.TaskGroup() as group:
            workers = []
            for name in LINKS:
                args = config[name]
                if (
                    args[0] != "/usr/bin/ssh"
                    or args[-3] != "-L"
                    or args[-2] != "127.0.0.1:18787:127.0.0.1:18787"
                    or "StrictHostKeyChecking=yes" not in args
                ):
                    raise ValueError("Paramètres SSH inattendus")
                args[-2] = str(paths[name]) + ":127.0.0.1:18787"
                workers.append(group.create_task(maintain(args, paths[name])))
            while not stop.is_set():
                try:
                    server = await asyncio.start_server(relay.handle, "127.0.0.1", port)
                    break
                except OSError as exc:
                    if exc.errno != errno.EADDRINUSE:
                        raise
                    await asyncio.sleep(0.2)
            else:
                for worker in workers:
                    worker.cancel()
                return
            relay.report("none")
            async with server:
                await stop.wait()
            if relay.clients:
                await asyncio.gather(*relay.clients, return_exceptions=True)
            for worker in workers:
                worker.cancel()


if __name__ == "__main__":
    asyncio.run(serve())
