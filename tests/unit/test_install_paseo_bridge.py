"""The bridge installer copies, backs up, patches provider options and reloads."""

import json
from pathlib import Path

import pytest

from tools import install_paseo_bridge as installer


def make_config(root: Path, *, with_provider: bool = True) -> Path:
    config = root / "config.json"
    providers: dict = {}
    if with_provider:
        providers["cortexmux"] = {"extends": "acp", "command": ["x", "y"]}
    config.write_text(json.dumps({"agents": {"providers": providers}}), encoding="utf-8")
    return config


def test_install_copies_backs_up_and_patches_config(tmp_path: Path) -> None:
    source = tmp_path / "paseo_acp.py"
    source.write_text("# nouveau pont\n", encoding="utf-8")
    dest = tmp_path / "installed" / "paseo_acp.py"
    dest.parent.mkdir()
    dest.write_text("# ancien pont\n", encoding="utf-8")
    config = make_config(tmp_path)

    notes = installer.install(source, dest, config, reload_daemon=False)

    assert dest.read_text(encoding="utf-8") == "# nouveau pont\n"
    backups = list((tmp_path / "installed").glob("before-install-*/paseo_acp.py"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "# ancien pont\n"
    data = json.loads(config.read_text(encoding="utf-8"))
    options = data["agents"]["providers"]["cortexmux"]["options"]
    assert options["clientCapabilities"] == {
        "fs": {"readTextFile": True, "writeTextFile": False},
        "terminal": False,
    }
    assert any("pont installé" in note for note in notes)


def test_install_without_existing_dest_skips_backup(tmp_path: Path) -> None:
    source = tmp_path / "paseo_acp.py"
    source.write_text("# pont\n", encoding="utf-8")
    dest = tmp_path / "fresh" / "paseo_acp.py"
    config = make_config(tmp_path)

    notes = installer.install(source, dest, config, reload_daemon=False)

    assert dest.is_file()
    assert not list((tmp_path / "fresh").glob("before-install-*"))
    assert not any("sauvegarde" in note for note in notes)


def test_install_missing_provider_is_noted(tmp_path: Path) -> None:
    source = tmp_path / "src_paseo_acp.py"
    source.write_text("# pont\n", encoding="utf-8")
    dest = tmp_path / "paseo_acp.py"
    config = make_config(tmp_path, with_provider=False)

    notes = installer.install(source, dest, config, reload_daemon=False)

    assert any("cortexmux" in note and "absent" in note for note in notes)
    data = json.loads(config.read_text(encoding="utf-8"))
    assert "options" not in data["agents"]["providers"].get("cortexmux", {})


def test_install_reload_failure_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "src_paseo_acp.py"
    source.write_text("# pont\n", encoding="utf-8")
    dest = tmp_path / "paseo_acp.py"
    config = make_config(tmp_path)

    class Result:
        returncode = 1
        stderr = "daemon injoignable\n"
        stdout = ""

    monkeypatch.setattr(installer.subprocess, "run", lambda *a, **k: Result())
    notes = installer.install(source, dest, config, reload_daemon=True)

    assert any("reload: ÉCHEC" in note and "daemon injoignable" in note for note in notes)


def test_main_no_reload_exits_zero(tmp_path: Path) -> None:
    source = tmp_path / "src_paseo_acp.py"
    source.write_text("# pont\n", encoding="utf-8")
    dest = tmp_path / "paseo_acp.py"
    config = make_config(tmp_path)
    monkey_source = installer.SOURCE

    try:
        installer.SOURCE = source
        code = installer.main(["--no-reload", "--config", str(config), "--dest", str(dest)])
    finally:
        installer.SOURCE = monkey_source

    assert code == 0
    assert dest.is_file()
