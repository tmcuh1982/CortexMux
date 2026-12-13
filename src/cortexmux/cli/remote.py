"""Loopback HTTP client commands, including SSH forwarded ports."""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
from pathlib import Path
from typing import Any

import httpx
import typer

from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import CortexMuxError
from cortexmux.server import serve, server_token

app = typer.Typer(
    help="Call the central CortexMux service through a local port.", no_args_is_help=True
)


def start(config: Path | None = typer.Option(None, "--config")) -> None:
    """Start an authenticated inference service on 127.0.0.1."""
    try:
        serve(CortexMuxConfig.load(path=config))
    except CortexMuxError as exc:
        typer.echo(exc.message, err=True)
        raise typer.Exit(2) from None


@app.callback()
def select(
    ctx: typer.Context,
    port: int = typer.Option(18787, min=1, max=65535, envvar="CORTEXMUX_SERVER_PORT"),
) -> None:
    """Choose a local service or SSH forwarded port."""
    ctx.obj = port


def _call(ctx: typer.Context, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        with httpx.Client(timeout=630, trust_env=False, follow_redirects=False) as client:
            response = client.request(
                "POST" if body else "GET",
                f"http://127.0.0.1:{ctx.obj}{path}",
                headers={"Authorization": "Bearer " + server_token()},
                json=body,
            )
            if response.status_code != 200:
                typer.echo(f"CortexMux HTTP {response.status_code}", err=True)
                raise typer.Exit(3)
            result = response.json()
            if isinstance(result, dict):
                return result
    except CortexMuxError as exc:
        typer.echo(exc.message, err=True)
        raise typer.Exit(2) from None
    except (httpx.HTTPError, ValueError):
        pass
    typer.echo("Cannot reach CortexMux. Check the service and SSH tunnel.", err=True)
    raise typer.Exit(3)


@app.command()
def models(ctx: typer.Context) -> None:
    """List model aliases allowed by the server."""
    typer.echo(json.dumps(_call(ctx, "/v1/models")))


@app.command()
def status(ctx: typer.Context) -> None:
    """Check the central service and pending request count."""
    typer.echo(json.dumps(_call(ctx, "/health")))


@app.command()
def chat(
    ctx: typer.Context,
    model: str = typer.Option(...),
    prompt: str = typer.Option(...),
    max_tokens: int = typer.Option(1024, min=1),
) -> None:
    """Send a single chat turn."""
    result = _call(
        ctx,
        "/v1/chat/completions",
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
        },
    )
    typer.echo(result["choices"][0]["message"]["content"])


@app.command()
def generate(
    ctx: typer.Context,
    model: str = typer.Option(...),
    prompt: str = typer.Option(...),
    max_tokens: int = typer.Option(1024, min=1),
) -> None:
    """Generate text on a server model."""
    result = _call(
        ctx, "/v1/completions", {"model": model, "prompt": prompt, "max_tokens": max_tokens}
    )
    typer.echo(result["choices"][0]["text"])


@app.command()
def structured(
    ctx: typer.Context,
    model: str = typer.Option(...),
    prompt: str = typer.Option(...),
    schema: Path = typer.Option(..., exists=True, dir_okay=False),
    think: bool | None = typer.Option(None, "--think/--no-think"),
    strict: bool = typer.Option(False, "--strict"),
    audit: bool = typer.Option(False, "--audit"),
    binding_id: str | None = typer.Option(None, "--binding-id"),
    max_tokens: int = typer.Option(1024, min=1),
) -> None:
    """Validate generated JSON using a schema read on this client."""
    try:
        if schema.stat().st_size > 1_048_576:
            raise ValueError
        definition = json.loads(schema.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        raise typer.BadParameter("Expected a JSON schema up to 1 MiB.") from None
    result = _call(
        ctx,
        "/v1/structured",
        {
            "model": model,
            "prompt": prompt,
            "json_schema": definition,
            "max_tokens": max_tokens,
            "think": think,
            "strict_json_schema": strict,
            "binding_id": binding_id,
        },
    )
    typer.echo(json.dumps(result if audit else result["parsed"], ensure_ascii=False))


@app.command()
def submit(
    ctx: typer.Context,
    operation: str,
    body: Path = typer.Argument(..., exists=True, dir_okay=False),
) -> None:
    """Send a JSON request file for vision, embeddings or systemone."""
    if operation not in {"vision", "embeddings", "systemone"}:
        raise typer.BadParameter("Expected vision, embeddings or systemone.")
    try:
        if body.stat().st_size > 1_048_576:
            raise ValueError
        data = json.loads(body.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not data:
            raise ValueError
    except (OSError, ValueError, RecursionError):
        raise typer.BadParameter("Expected a JSON object up to 1 MiB.") from None
    typer.echo(json.dumps(_call(ctx, "/v1/" + operation, data), ensure_ascii=False))


image_app = typer.Typer(help="Render or edit an image on the Studio.", no_args_is_help=True)
app.add_typer(image_app, name="image")


def _image(
    ctx: typer.Context,
    model: str,
    prompt: str,
    output: Path,
    size: str,
    steps: int,
    seed: int | None,
    binding_id: str | None,
    image: Path | None,
) -> None:
    from cortexmux.providers.mflux import MAX_BYTES, ImageOptions

    if output.suffix.lower() != ".png" or output.exists() or not output.parent.is_dir():
        raise typer.BadParameter("Choose a new PNG file in an existing directory.")
    try:
        options = ImageOptions(
            prompt=prompt,
            size=size,
            steps=steps,
            seed=seed if seed is not None else secrets.randbits(32),
        )
    except ValueError:
        raise typer.BadParameter("Invalid prompt, size, steps or seed.") from None
    body = {"model": model, **options.model_dump(), "binding_id": binding_id}
    if image is not None:
        try:
            if not image.is_file() or image.stat().st_size > MAX_BYTES:
                raise ValueError
            body["image_base64"] = base64.b64encode(image.read_bytes()).decode()
        except (OSError, ValueError):
            raise typer.BadParameter("Expected an image up to 6 MiB.") from None
    result = _call(ctx, "/v1/images/edits" if image else "/v1/images/generations", body)
    try:
        png = base64.b64decode(result["data"][0]["b64_json"], validate=True)
        if (
            not png.startswith(b"\x89PNG\r\n\x1a\n")
            or len(png) > MAX_BYTES
            or hashlib.sha256(png).hexdigest() != result["audit"]["output_sha256"]
        ):
            raise ValueError
        with output.open("xb") as file:
            file.write(png)
    except (ValueError, TypeError, KeyError, IndexError, OSError):
        typer.echo("Cannot validate or save the returned PNG.", err=True)
        raise typer.Exit(3) from None
    typer.echo(json.dumps({"output": str(output), "audit": result["audit"]}))


@image_app.command("generate")
def generate_image(
    ctx: typer.Context,
    prompt: str = typer.Option(...),
    output: Path = typer.Option(...),
    model: str = "qwen-image-2.1",
    size: str = "512x512",
    steps: int = 24,
    seed: int | None = None,
    binding_id: str | None = None,
) -> None:
    """Generate a new PNG from a text prompt."""
    _image(ctx, model, prompt, output, size, steps, seed, binding_id, None)


@image_app.command("edit")
def edit_image(
    ctx: typer.Context,
    prompt: str = typer.Option(...),
    image: Path = typer.Option(..., exists=True, dir_okay=False),
    output: Path = typer.Option(...),
    model: str = "qwen-image-2.1",
    size: str = "512x512",
    steps: int = 24,
    seed: int | None = None,
    binding_id: str | None = None,
) -> None:
    """Edit a local reference using a natural language instruction."""
    _image(ctx, model, prompt, output, size, steps, seed, binding_id, image)
