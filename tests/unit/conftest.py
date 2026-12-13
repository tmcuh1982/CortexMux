"""Isolate unit tests from the machine's active provider configuration."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def isolate_user_config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Use an empty user configuration directory unless a test supplies a file."""
    monkeypatch.setattr("cortexmux.core.config.user_config_dir", lambda _: str(tmp_path / "config"))
