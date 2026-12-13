"""Offline Qwen Image 2.1 worker sharing admission with the Studio MLX client."""

import asyncio
import base64
import contextlib
import hashlib
import json
import secrets
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator

from cortexmux.core.exceptions import (
    ConfigurationError,
    InvalidRequestError,
    ProviderCapacityError,
    ProviderResponseError,
)
from cortexmux.providers.mlx.client import MLXClient
from cortexmux.providers.mlx.receipt import current_receipt

MODEL = "qwen-image-2.1"
REVISION = "d26bb61231c349cf6b7896fa83353113880e1ba3"
MAX_BYTES = 6 * 1024 * 1024


class ImageOptions(BaseModel):
    """Bounded single-image controls for the local Studio profile."""

    model_config = ConfigDict(strict=True, extra="forbid")
    prompt: str = Field(min_length=1, max_length=4000)
    size: str = Field(default="512x512", pattern=r"^[1-9][0-9]{2,3}x[1-9][0-9]{2,3}$")
    seed: int = Field(default_factory=lambda: secrets.randbits(32), ge=0, lt=2**32)
    steps: int = Field(default=24, ge=1, le=60)
    n: Literal[1] = 1
    response_format: Literal["b64_json"] = "b64_json"

    @model_validator(mode="after")
    def check_limits(self) -> "ImageOptions":
        """Enforce the pixel budget before admission."""
        w, h = map(int, self.size.split("x"))
        if (
            not self.prompt.strip()
            or "\0" in self.prompt
            or w * h > 1048576
            or any(i % 32 or not 256 <= i <= 1024 for i in (w, h))
        ):
            raise ValueError("Invalid image parameters.")
        return self


def describe_image() -> dict[str, Any]:
    """Describe the pinned executable profile without exposing local paths."""
    item = {
        "id": MODEL,
        "object": "model",
        "provider": "mflux",
        "physical_model": "Qwen/Qwen-Image-2.1",
        "revision": REVISION,
        "quantization_bits": 8,
        "mflux_version": "0.24.0",
        "operations": ["images/generations", "images/edits"],
        "max_pixels": 1048576,
        "max_steps": 60,
        "tools": False,
        "capture_private": False,
        "structured_profile": None,
        "structured_think": [],
        "strict_json_schema": False,
    }
    item["binding_id"] = hashlib.sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()
    return item


def validate_runtime(root: Path) -> None:
    """Check local snapshot selection and the isolated interpreter."""
    repo = root / "hf/hub/models--Qwen--Qwen-Image-2.1"
    try:
        if (
            (root / "env/bin/python").is_file()
            and (repo / "refs/main").read_text().strip() == REVISION
            and (repo / "snapshots" / REVISION / "model_index.json").is_file()
        ):
            return
    except OSError:
        pass
    raise ConfigurationError("Missing or incompatible MFLUX runtime or Qwen snapshot.")


async def _render(root: Path, options: ImageOptions, reference: bytes | None) -> bytes:
    validate_runtime(root)
    if sys.platform != "darwin":
        raise ConfigurationError("MFLUX requires macOS.")
    check = await asyncio.create_subprocess_exec(
        "/usr/sbin/sysctl",
        "-n",
        "kern.memorystatus_vm_pressure_level",
        stdout=asyncio.subprocess.PIPE,
    )
    pressure, _ = await check.communicate()
    if check.returncode or pressure.strip() != b"1":
        raise ProviderCapacityError("Memory pressure prevents image admission.")
    width, height = map(int, options.size.split("x"))
    env = {
        "HOME": str(Path.home()),
        "PATH": "/usr/bin:/bin",
        "HF_HOME": str(root / "hf"),
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
        "MPLCONFIGDIR": str(root / "mpl"),
        "XDG_CACHE_HOME": str(root / "cache"),
    }
    with tempfile.TemporaryDirectory(prefix="cortexmux-image-") as directory:
        work = Path(directory)
        if reference is not None:
            (work / "reference.bin").write_bytes(reference)
        proc = await asyncio.create_subprocess_exec(
            str(root / "env/bin/python"),
            "-I",
            str(Path(__file__).with_name("mflux_worker.py").resolve()),
            cwd=work,
            env=env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        try:
            await proc.communicate(
                json.dumps(
                    dict(
                        width=width,
                        height=height,
                        prompt=options.prompt,
                        steps=options.steps,
                        seed=options.seed,
                    )
                ).encode()
            )
        finally:
            if proc.returncode is None:
                with contextlib.suppress(ProcessLookupError):
                    proc.kill()
                await proc.wait()
        if proc.returncode == 2:
            raise InvalidRequestError("Invalid reference image.")
        out = work / "result.png"
        if proc.returncode or not out.is_file() or out.stat().st_size > MAX_BYTES:
            raise ProviderResponseError("Image worker failed.")
        return out.read_bytes()


async def generate_image(
    client: MLXClient, root: Path, options: ImageOptions, reference: bytes | None
) -> dict[str, Any]:
    """Execute one non-replayed native job under the associated MLX queue lease."""
    if client.queue is None:
        raise ConfigurationError("MFLUX needs the Studio queue.")
    if reference is not None and (
        len(reference) > MAX_BYTES
        or not reference.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff"))
    ):
        raise InvalidRequestError("Expected bounded PNG or JPEG.")

    async def render() -> dict[str, Any]:
        receipt = current_receipt.get()
        start = time.monotonic()
        if receipt:
            receipt.metadata.update(
                configured_model="Qwen/Qwen-Image-2.1",
                snapshot_revision=REVISION,
                quantization_bits=8,
                seed=options.seed,
                steps=options.steps,
                size=options.size,
            )
        try:
            png = await _render(root, options, reference)
        except OSError:
            raise ProviderResponseError("MFLUX unavailable.") from None
        finally:
            if receipt:
                receipt.metadata["duration_seconds"] = round(time.monotonic() - start, 3)
        result = ImageResult(
            id=str(uuid4()),
            created=int(time.time()),
            seed=options.seed,
            data=[ImageData(b64_json=base64.b64encode(png).decode())],
        )
        if receipt:
            receipt.metadata.update(
                output_sha256=hashlib.sha256(png).hexdigest(), finish_reason="stop"
            )
        return result.model_dump()

    return await client.run_queued(MODEL, render, retry=False)


class ImageData(BaseModel):
    """One encoded PNG."""

    b64_json: str = Field(repr=False)


class ImageResult(BaseModel):
    """Normalized response before the shared audit envelope is attached."""

    id: str
    created: int
    model: str = MODEL
    seed: int
    data: list[ImageData] = Field(min_length=1, max_length=1)
