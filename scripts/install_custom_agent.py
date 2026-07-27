#!/usr/bin/env python3
"""Install the plugin's custom biomedical video director agent."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


AGENT_FILENAME = "biomedical-evidence-video-director.toml"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--destination",
        type=Path,
        default=Path.home() / ".codex" / "agents" / AGENT_FILENAME,
        help="Override the custom-agent destination path",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace a different existing agent file",
    )
    args = parser.parse_args()

    plugin_root = Path(__file__).resolve().parent.parent
    source = plugin_root / "assets" / "custom-agents" / AGENT_FILENAME
    destination = args.destination.expanduser().resolve()

    if not source.is_file():
        raise SystemExit(f"Bundled agent template is missing: {source}")

    if destination.exists():
        if destination.read_bytes() == source.read_bytes():
            print(f"Agent already installed and current: {destination}")
            return
        if not args.force:
            raise SystemExit(
                f"A different agent file already exists: {destination}\n"
                "Re-run with --force only if replacement is intended."
            )

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    print(f"Installed custom agent: {destination}")


if __name__ == "__main__":
    main()
