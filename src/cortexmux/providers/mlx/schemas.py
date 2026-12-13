"""Versioned MLX compatibility profiles and deployment bindings."""

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


@dataclass(frozen=True)
class MLXCompatibilityProfile:
    """Identity of a qualified transport contract."""

    provider: str
    protocol: str
    server_family: str
    server_version: str
    model: str
    revision: str


MAGISTRAL_R1 = MLXCompatibilityProfile(
    provider="mlx_vlm",
    protocol="openai-chat-completions",
    server_family="mlx-vlm",
    server_version="0.7.11",
    model="lmstudio-community/Magistral-Small-2509-MLX-8bit",
    revision="magistral-small-2509-mlx-8bit-r1",
)


class MLXProfileBinding(BaseModel):
    """Explicit mapping from a canonical model to a private server selector."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    profile: Literal["magistral-small-2509-mlx-8bit-r1"]
    selector: str = Field(min_length=1, repr=False)
    reported_selectors: tuple[str, ...] = Field(default=(), repr=False)
