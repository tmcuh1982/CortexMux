"""Loopback integration benchmark. Run with PYTHONPATH=src python examples/queue_benchmark.py."""

import argparse
import asyncio
import itertools
import json
import multiprocessing as mp
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from cortexmux.cli.queue import _summary


class LocalServer(ThreadingHTTPServer):
    """Allow a full uncoordinated burst in the listener backlog."""

    request_queue_size = 128


class Handler(BaseHTTPRequestHandler):
    """Simulate one cold load refusal per model and slower model switches."""

    def log_message(self, format: str, *args: Any) -> None:
        """Silence access logs."""

    def do_POST(self) -> None:
        """Record actual concurrent HTTP work."""
        global active, peak, last, switches, calls
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        model = data["model"]
        with lock:
            calls += 1
            active += 1
            peak = max(active, peak)
            refused = model == "I" and model not in seen
            seen.add(model)
            changed = model != last
            if not refused:
                switches += int(changed)
                last = model
        time.sleep(0.015 if changed else 0.005)
        with lock:
            active -= 1
        self.send_response(507 if refused else 200)
        self.end_headers()
        self.wfile.write(
            b'{"error":{"type":"InsufficientMemoryError"}}'
            if refused
            else b'{"choices":[{"message":{"content":"ok"}}]}'
        )


def worker(args: tuple[str, str, str, str, int]) -> list[tuple[str, str, float, str]]:
    """Issue a pair of overlapping logical requests."""
    from cortexmux.core.exceptions import CortexMuxError
    from cortexmux.providers.mlx.client import MLXClient
    from cortexmux.queue import QueueConfig

    url, path, mode, models, offset = args

    async def run() -> list[tuple[str, str, float, str]]:
        config = QueueConfig(
            path=Path(path),
            strategy="fifo" if mode == "B" else "model_affinity",
            delays=(0.04, 0.08) if mode == "D" else (),
            jitter=0,
        )

        async def send(index: int, model: str) -> tuple[str, str, float, str]:
            priority = ("interactive", "normal", "background")[index % 3]
            client = MLXClient(
                url,
                coordinator=None
                if mode == "A"
                else config.model_copy(update={"priority": priority}),
            )
            prompt = "synthetic " * (1 if index % 2 else 512)
            started = time.monotonic()
            outcome = "ok"
            try:
                result = await client.complete(
                    {"model": model, "messages": [{"role": "user", "content": prompt}]},
                    request_id="synthetic",
                )
                assert result["choices"][0]["message"]["content"] == "ok"
            except CortexMuxError as exc:
                outcome = type(exc).__name__
            finally:
                await client.close()
            return model, priority, time.monotonic() - started, outcome

        return list(await asyncio.gather(*(send(i, m) for i, m in enumerate(models, offset))))

    return asyncio.run(run())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("counts", nargs="*", type=int, default=[2, 4, 8, 16])
    parser.add_argument("--modes", default="ABCD")
    args = parser.parse_args()
    lock = threading.Lock()
    with (
        LocalServer(("127.0.0.1", 0), Handler) as server,
        tempfile.TemporaryDirectory() as folder,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}"
        for n in args.counts:
            with mp.get_context("spawn").Pool(n) as pool:
                pool.map(worker, [("", "", "A", "", 0)] * n, chunksize=1)
                mixes = ("Q" * 10, "QQIQQIQQIQ", "QI" * 5, "QIGQIQIGQI")
                for run, mix in itertools.product(range(2), mixes):
                    for mode in "ABCD" if not run else "DCBA":
                        if mode not in args.modes:
                            continue
                        active = peak = calls = switches = 0
                        last = "" if run == 0 else "Q"
                        seen: set[str] = set()
                        path = f"{folder}/{mode}{n}-{mix}-{run}"
                        start = time.monotonic()
                        work = [
                            (url, path, mode, (mix * ((2 * n + 9) // 10))[i::n], i)
                            for i in range(n)
                        ]
                        results = list(
                            itertools.chain.from_iterable(pool.map(worker, work, chunksize=1))
                        )
                        elapsed = time.monotonic() - start
                        ok = sum(r[-1] == "ok" for r in results)
                        report = dict(
                            processes=n,
                            mode=mode,
                            mix=mix,
                            warm=bool(run),
                            ok=ok,
                            first_try=ok - max(0, calls - len(results)),
                            calls=calls,
                            peak=peak,
                            switches=switches,
                            seconds=elapsed,
                            rpm=60 * ok / elapsed,
                            success_s=_summary([r[2] for r in results if r[-1] == "ok"]),
                            failed_s=_summary([r[2] for r in results if r[-1] != "ok"]),
                            samples=results,
                        )
                        print(json.dumps(report), flush=True)
                        if mode != "A":
                            assert peak == 1 and ok == len(results) - (mode != "D" and "I" in mix)
        server.shutdown()
