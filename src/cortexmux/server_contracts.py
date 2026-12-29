"""Fixed Studio profiles and authenticated model discovery."""

import hashlib
import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from cortexmux.behavior import (
    BehaviorBinding,
    BehaviorProfile,
    BehaviorRules,
    ModelIdentity,
    SyntaxFixture,
)
from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import ConfigurationError, ProviderResponseError

_NANO = "NemoChonk-Nano-95B-A7B-Preview-oQ3e-mtp"
_STUDIO = {
    _NANO: "nano-95b-a7b-oq3e-mtp",
    "Qwen4-35B-A3B-oQ4e-mtp": "qwen4-35b-oq4e-mtp",
    "Inkling-2-Mini-oQ4e-mtp": "inkling-2-mini-oq4e-mtp",
    "gemma-4-31b-it-4bit": "gemma-4-31b-4bit",
}


def studio_binding(model: str, version: str | None) -> BehaviorBinding:
    """Bind the exact deployed selector, with offline syntax qualification only."""
    if (
        model not in _STUDIO
        or version not in ("0.8.5", "0.8.7")
        or (model == _NANO and version != "0.8.7")
    ):
        raise ConfigurationError("Unknown Studio model or oMLX version.")
    identity = ModelIdentity(server="omlx", server_version=version, model=model)
    fence = not model.startswith("Qwen")
    profile = BehaviorProfile(
        profile_id="studio-" + _STUDIO[model],
        revision=1,
        provider="omlx",
        identity=identity,
        rules=BehaviorRules(
            reasoning="omlx",
            omlx_configurable_think=True,
            inkling_zero_budget=model.startswith("Inkling"),
            json_fence=fence,
            sampling=("temperature", "top_p"),
        ),
        fixtures=(
            SyntaxFixture(raw='{"n":2}', accepted=True),
            SyntaxFixture(raw="[1]", accepted=False),
            SyntaxFixture(raw='\x60\x60\x60json\n{"n":2}\n\x60\x60\x60', accepted=fence),
        ),
    )
    binding = BehaviorBinding(identity=identity, profile=profile, qualification_policy="offline")
    binding.validate_target("omlx", model, version)
    return binding


def describe(config: CortexMuxConfig, alias: str) -> dict[str, Any]:
    """Hash the public routing contract without credentials or network locations."""
    target = config.server.models[alias]
    settings = getattr(config.providers, target.provider)
    operations: list[str] = (
        ["chat", "completions", "structured"] if target.kind == "text" else [target.kind]
    )
    if (
        target.provider == "mlx_vlm"
        and settings.defaults.vision == target.model
        and target.kind == "text"
    ):
        operations.append("vision")
    binding = settings.behavior_profiles.get(target.model)
    if target.studio_profile:
        if target.kind != "text" or target.provider != "mlx_vlm" or binding:
            raise ConfigurationError("Studio profiles require a dedicated mlx_vlm target.")
        binding = studio_binding(target.model, settings.server_version)
    elif target.kind == "text" and (target.provider == "omlx" or binding):
        if not binding:
            raise ConfigurationError("Missing oMLX behavior profile.")
        binding.validate_target(target.provider, target.model, settings.server_version)
        operations = ["structured"]
    profile = binding.profile if binding else None
    item = {
        "id": alias,
        "object": "model",
        "provider": target.provider,
        "physical_model": target.model,
        "declared_server_version": settings.server_version,
        "operations": operations,
        "max_tokens": target.legacy_max_tokens or target.max_tokens or config.server.max_tokens,
        "tools": False,
        "structured_think": (
            []
            if not profile or profile.rules.reasoning == "unsupported"
            else [False]
            if (
                target.studio_profile
                and (target.model.startswith("gemma-") or target.model == _NANO)
            )
            or (profile.provider == "omlx" and not profile.rules.omlx_configurable_think)
            else [False, True]
        ),
        "capture_private": target.capture_private,
        "structured_profile": (
            {
                "id": profile.profile_id,
                "revision": profile.revision,
                "fingerprint": profile.fingerprint,
                "provider": profile.provider,
                "rules": profile.rules.model_dump(mode="json"),
            }
            if profile
            else None
        ),
        "strict_json_schema": bool(binding and binding.identity.server == "omlx"),
    }
    item["binding_id"] = hashlib.sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()
    return item


class _Vector(BaseModel):
    model_config = ConfigDict(strict=True, allow_inf_nan=False)
    index: int = Field(ge=0)
    embedding: list[float] = Field(min_length=1, max_length=65536)


def vectors(data: dict[str, Any], size: int) -> list[dict[str, Any]]:
    """Reject missing, duplicate, malformed and nonuniform embedding rows."""
    rows = data.get("data")
    if not isinstance(rows, list) or len(rows) != size:
        raise ProviderResponseError("Unexpected embedding count.")
    try:
        values = sorted((_Vector.model_validate(row) for row in rows), key=lambda row: row.index)
    except ValueError:
        raise ProviderResponseError("Malformed embedding.") from None
    if any(
        row.index != i or len(row.embedding) != len(values[0].embedding)
        for i, row in enumerate(values)
    ):
        raise ProviderResponseError("Invalid embedding indices or dimensions.")
    return [{"object": "embedding", **row.model_dump()} for row in values]
