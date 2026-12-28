"""Deploy the ACP bridge and its Paseo provider options, then reload the daemon.

Idempotent: each run backs up the previously installed bridge with a timestamp,
rewrites ``options.clientCapabilities`` for the ``cortexmux`` provider (the
declaration Paseo needs before it answers ``fs/read_text_file``), and asks the
running daemon to reload its config. Usage::

    python tools/install_paseo_bridge.py [--no-reload] [--config PATH]
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

SOURCE = Path(__file__).resolve().parent / "paseo_acp.py"
DEST = Path.home() / ".local" / "share" / "cortexmux" / "paseo" / "paseo_acp.py"
CONFIG = Path.home() / ".paseo" / "config.json"
CLIENT_CAPABILITIES: dict[str, Any] = {
    "fs": {"readTextFile": True, "writeTextFile": False},
    "terminal": False,
}


def install(
    source: Path,
    dest: Path,
    config: Path,
    *,
    reload_daemon: bool = True,
) -> list[str]:
    """Copy the bridge, patch provider options and reload; return action notes."""
    notes: list[str] = []
    if not source.is_file():
        raise FileNotFoundError(f"pont source introuvable: {source}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file():
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = dest.parent / f"before-install-{stamp}" / dest.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dest, backup)
        notes.append(f"sauvegarde: {backup}")
    shutil.copy2(source, dest)
    notes.append(f"pont installé: {dest}")
    if config.is_file():
        data = json.loads(config.read_text(encoding="utf-8"))
        providers = data.get("agents", {}).get("providers", {})
        provider = providers.get("cortexmux")
        if not isinstance(provider, dict):
            notes.append("config: provider « cortexmux » absent, options non appliquées")
        else:
            options = provider.setdefault("options", {})
            options["clientCapabilities"] = CLIENT_CAPABILITIES
            config.write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            notes.append(f"options clientCapabilities appliquées: {config}")
    else:
        notes.append(f"config absente ({config}), options non appliquées")
    if reload_daemon:
        result = subprocess.run(
            ["paseo", "daemon", "reload"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            notes.append("paseo daemon reload: OK")
        else:
            detail = (result.stderr or result.stdout).strip().splitlines()
            notes.append(
                "paseo daemon reload: ÉCHEC "
                + (detail[-1] if detail else f"code {result.returncode}")
            )
    return notes


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns a process exit code."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-reload", action="store_true", help="ne pas recharger le daemon")
    parser.add_argument("--config", type=Path, default=CONFIG, help="chemin de config.json")
    parser.add_argument("--dest", type=Path, default=DEST, help="chemin d'installation du pont")
    args = parser.parse_args(argv)
    try:
        for note in install(SOURCE, args.dest, args.config, reload_daemon=not args.no_reload):
            print(note)
    except (FileNotFoundError, OSError, ValueError) as exc:
        print(f"installation impossible: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
