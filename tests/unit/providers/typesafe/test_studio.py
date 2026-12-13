"""Exercise the Studio transport with an offline SSH stand-in."""

import json
import os
from pathlib import Path

import pytest

from cortexmux import CortexMux
from cortexmux.core.config import CortexMuxConfig
from cortexmux.core.exceptions import InvalidRequestError, RemoteHostNotAllowedError
from cortexmux.schemas.decisions import NoulAnswer, NoulQuestion, ScoreQuestion


def studio_config(hosts: list[str]) -> CortexMuxConfig:
    """Create a Studio-only decision configuration without credentials."""
    return CortexMuxConfig.model_validate(
        {
            "core": {"approved_hosts": hosts},
            "providers": {
                "typesafe": {
                    "enabled": True,
                    "ssh": {
                        "host": "studio.test",
                        "user": "test",
                        "identity_file": "/fixture/id",
                        "launcher": "/test dir/predict.sh",
                    },
                }
            },
        }
    )


def test_studio_requires_host_approval() -> None:
    with pytest.raises(RemoteHostNotAllowedError):
        CortexMux(studio_config([]))


def test_decide_over_ssh(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ssh = tmp_path / "ssh"
    request = tmp_path / "request.json"
    monkeypatch.setenv("JEV_TEST_REQUEST", str(request))
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    ssh.write_text("""#!/bin/sh
case "$*" in
  *"test -x '/test dir/predict.sh'") exit 0 ;;
  *"test@studio.test '/test dir/predict.sh'") cat > "$JEV_TEST_REQUEST" ;;
  *) exit 1 ;;
esac
echo '{"model":"jev_text","answers":{"q":{"type":"bool","value":false,"probability":0.02}}}'
""")
    ssh.chmod(0o700)
    with CortexMux(studio_config(["studio.test"])) as mux:
        response = mux.decide("A synthetic ticket", {"q": NoulQuestion(instructions="Refund?")})
        assert response.model == "JEV-9B-MLX-NVFP4"
        assert response.provider == "typesafe"
        assert response.answers["q"] == NoulAnswer(type="noul", noul=0.02)
        assert json.loads(request.read_text()) == {
            "state": "A synthetic ticket",
            "questions": {"q": {"type": "noul", "instructions": "Refund?"}},
        }
        with pytest.raises(InvalidRequestError, match="six levels"):
            mux.decide("test", {"q": ScoreQuestion(instructions="score", criteria=["low", "high"])})
