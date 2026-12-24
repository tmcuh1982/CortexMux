"""Offline selection tests for the standalone macOS relay."""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from tools.cortexmux_tunnel import LINKS, Relay


@pytest.mark.asyncio
@pytest.mark.parametrize(("delay", "expected"), [(0.01, "thunderbolt"), (30, "ethernet")])
async def test_preference_has_a_deadline(tmp_path: Path, delay: float, expected: str) -> None:
    (tmp_path / "mode").write_text("auto")

    async def probe(path: Path) -> bool:
        if path.name == "thunderbolt":
            await asyncio.sleep(delay)
        return True

    paths = {name: tmp_path / name for name in LINKS}
    relay = Relay(tmp_path, paths, probe)
    with patch("asyncio.open_unix_connection", new_callable=AsyncMock) as connect:
        connect.return_value = (object(), object())
        link, _, _ = await asyncio.wait_for(relay.connect(), 1)
        assert link == expected
        connect.assert_awaited_once_with(paths[link])
