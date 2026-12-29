import pytest

from cortexmux.core.exceptions import ConfigurationError
from cortexmux.server_contracts import studio_binding

NANO = "NemoChonk-Nano-95B-A7B-Preview-oQ3e-mtp"


def test_nano_exact_studio_profile() -> None:
    binding = studio_binding(NANO, "0.8.7")
    assert binding.identity.model == NANO
    assert binding.profile.rules.json_fence
    for model, version in [(NANO, "0.8.5"), (NANO, "0.8.6"), (NANO + "-other", "0.8.7")]:
        with pytest.raises(ConfigurationError):
            studio_binding(model, version)


@pytest.mark.parametrize(
    "model", ["Qwen4-35B-A3B-oQ4e-mtp", "Inkling-2-Mini-oQ4e-mtp", "gemma-4-31b-it-4bit"]
)
def test_studio_version_is_pinned(model: str) -> None:
    old = studio_binding(model, "0.8.5")
    new = studio_binding(model, "0.8.7")
    assert old.profile.rules == new.profile.rules
    assert old.profile.fingerprint != new.profile.fingerprint


def test_nano_catalog_contract() -> None:
    from cortexmux.core.config import CortexMuxConfig
    from cortexmux.server_contracts import describe

    cfg = CortexMuxConfig.model_validate(
        {
            "server": {
                "models": {"nano": {"studio_profile": True, "provider": "mlx_vlm", "model": NANO}}
            },
            "providers": {
                "mlx_vlm": {
                    "enabled": True,
                    "server_version": "0.8.7",
                    "base_url": "http://127.0.0.1:8081",
                }
            },
        }
    )
    item = describe(cfg, "nano")
    assert item["structured_think"] == [False]
    assert item["strict_json_schema"]
    assert "vision" not in item["operations"]
