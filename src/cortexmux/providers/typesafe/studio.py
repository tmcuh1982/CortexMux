"""SSH transport for a fixed JEV decision launcher on a Mac Studio."""

from __future__ import annotations

import asyncio
import contextlib
import json
import shlex
from typing import Any

from cortexmux.core.config import CoreConfig, TypeSafeConfig
from cortexmux.core.exceptions import (
    ConfigurationError,
    InvalidRequestError,
    ProviderResponseError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    RemoteHostNotAllowedError,
)

_MODEL = "JEV-9B-MLX-NVFP4"


class StudioDecisionClient:
    """Run one prediction per SSH process using the launcher's JSON contract."""

    def __init__(self, settings: TypeSafeConfig, core: CoreConfig) -> None:
        ssh = settings.ssh
        if ssh is None:
            raise ConfigurationError("Missing JEV SSH destination.")
        if ssh.host not in core.approved_hosts and not core.allow_remote_hosts:
            raise RemoteHostNotAllowedError(
                "JEV SSH host requires explicit approval.", host=ssh.host
            )
        if settings.default_model not in {_MODEL, "jev-latest"}:
            raise ConfigurationError("JEV Studio launcher serves only " + _MODEL)
        self._timeout = settings.timeout_seconds
        self._launcher = shlex.quote(ssh.launcher)
        self._ssh = [
            "ssh",
            "-F",
            "/dev/null",
            "-T",
            "-o",
            "BatchMode=yes",
            "-o",
            "StrictHostKeyChecking=yes",
            "-o",
            "IdentitiesOnly=yes",
            "-i",
            str(ssh.identity_file.expanduser()),
        ]
        if ssh.host_key_alias:
            self._ssh.extend(["-o", f"HostKeyAlias={ssh.host_key_alias}"])
        self._ssh.append(f"{ssh.user}@{ssh.host}")

    async def list_models(self) -> dict[str, Any]:
        """Check that SSH can execute the configured launcher on the Studio."""
        await self._run(f"test -x {self._launcher}", b"", self._timeout)
        return {"models": [{"name": _MODEL}, {"name": "jev-latest"}]}

    async def _run(self, command: str, data: bytes, timeout: float) -> bytes:
        process = None
        try:
            async with asyncio.timeout(timeout):
                process = await asyncio.create_subprocess_exec(
                    *self._ssh,
                    command,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.DEVNULL,
                )
                assert process.stdin and process.stdout
                process.stdin.write(data)
                process.stdin.close()
                output = bytearray()
                while chunk := await process.stdout.read(65536):
                    output.extend(chunk)
                    if len(output) > 4_000_000:
                        raise ProviderResponseError(
                            "JEV Studio output exceeds the limit.", provider="typesafe"
                        )
                if await process.wait() != 0:
                    raise ProviderUnavailableError(
                        "JEV Studio command failed.", provider="typesafe"
                    )
                return bytes(output)
        except TimeoutError:
            raise ProviderTimeoutError(
                "JEV Studio request timed out.", provider="typesafe"
            ) from None
        except OSError:
            raise ProviderUnavailableError(
                "JEV Studio SSH unavailable.", provider="typesafe"
            ) from None
        finally:
            if process is not None and process.returncode is None:
                with contextlib.suppress(ProcessLookupError):
                    process.kill()
                await process.communicate()

    async def evaluate(
        self, payload: dict[str, Any], *, request_id: str, timeout: float | None = None
    ) -> dict[str, Any]:
        """Translate JEV's boolean, choice and score outputs to the decision contract."""
        if payload["model"] not in {_MODEL, "jev-latest"}:
            raise InvalidRequestError("Unknown Studio model.", provider="typesafe")
        questions = {}
        for name, spec in payload["questions"].items():
            question = dict(spec)
            kind = question["type"]
            if kind == "score" and len(question["criteria"]) != 6:
                raise InvalidRequestError(
                    "JEV Studio scores require six levels.", provider="typesafe"
                )
            if kind in {"score", "noul"} and question.get("criteria"):
                # The Studio model only puts option indices into the score prompt.
                criteria = question["criteria"]
                if kind == "noul":
                    del question["criteria"]
                else:
                    criteria = dict(enumerate(criteria))
                question["instructions"] += "\n" + json.dumps(criteria, ensure_ascii=False)
            questions[name] = question
        state = payload["state"]
        if isinstance(state, list):
            state = json.dumps(state, ensure_ascii=False)
        body = json.dumps({"state": state, "questions": questions}, ensure_ascii=False).encode()
        output = await self._run(self._launcher, body, timeout or self._timeout)
        try:
            result = json.loads(output)
            if result["model"] != "jev_text" or not isinstance(result["answers"], dict):
                raise ValueError
            answers = {}
            for name, answer in result["answers"].items():
                kind = answer["type"]
                if kind == "bool":
                    answers[name] = {"type": "noul", "noul": answer["probability"]}
                elif kind in {"score", "choice"}:
                    normalized = {
                        "type": kind,
                        kind: answer["value"],
                        "probabilities": answer["probabilities"],
                        "confidence": answer["metadata"]["confidence"],
                    }
                    if kind == "score":
                        normalized["legend"] = answer["metadata"]["legend"]
                    answers[name] = normalized
                else:
                    raise ValueError
            return {"model": _MODEL, "answers": answers, "usage": result.get("usage")}
        except (ValueError, TypeError, KeyError):
            raise ProviderResponseError(
                "Invalid JEV Studio response.", provider="typesafe", request_id=request_id
            ) from None

    async def close(self) -> None:
        """Each invocation owns and reaps its SSH process."""
