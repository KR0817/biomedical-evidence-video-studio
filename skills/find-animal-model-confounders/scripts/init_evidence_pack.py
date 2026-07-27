#!/usr/bin/env python3
"""Create a fresh evidence-pack directory from bundled templates."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


TEMPLATES = {
    "study-matrix-template.csv": "study-matrix.csv",
    "evidence-dossier-template.md": "evidence-dossier.md",
    "query-log-template.md": "query-log.md",
    "figure-license-ledger-template.md": "figure-license-ledger.md",
    "next-searches-template.md": "next-searches.md",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", help="New or empty evidence-pack directory")
    parser.add_argument("--force", action="store_true", help="Overwrite template files only")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    assets_dir = script_dir.parent / "assets"
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    for source_name, destination_name in TEMPLATES.items():
        source = assets_dir / source_name
        destination = output_dir / destination_name
        if destination.exists() and not args.force:
            raise SystemExit(f"Refusing to overwrite {destination}; use --force")
        shutil.copy2(source, destination)

    print(f"Created evidence pack: {output_dir}")
    for destination_name in TEMPLATES.values():
        print(f"- {destination_name}")


if __name__ == "__main__":
    main()
