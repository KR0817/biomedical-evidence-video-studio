#!/usr/bin/env python3
"""Create a biomedical-video working pack and Remotion starter."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


FILES = {
    "project-brief-template.md": "project-brief.md",
    "narration-script-template.md": "narration-script.md",
    "storyboard-template.md": "storyboard.md",
    "claim-source-map-template.csv": "claim-source-map.csv",
    "generated-asset-ledger-template.csv": "generated-asset-ledger.csv",
    "captions-template.json": "captions.json",
    "review-notes-template.md": "review-notes.md",
    "release-copy-template.md": "release-copy.md",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", help="New or empty video-pack directory")
    parser.add_argument("--force", action="store_true", help="Overwrite bundled templates")
    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parent.parent
    assets_dir = skill_dir / "assets"
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    for source_name, destination_name in FILES.items():
        source = assets_dir / source_name
        destination = output_dir / destination_name
        if destination.exists() and not args.force:
            raise SystemExit(f"Refusing to overwrite {destination}; use --force")
        shutil.copy2(source, destination)

    remotion_source = assets_dir / "remotion-template"
    remotion_destination = output_dir / "remotion"
    if remotion_destination.exists() and not args.force:
        raise SystemExit(f"Refusing to overwrite {remotion_destination}; use --force")
    shutil.copytree(remotion_source, remotion_destination, dirs_exist_ok=args.force)

    for relative in ("public/papers", "public/medical", "outputs"):
        (remotion_destination / relative).mkdir(parents=True, exist_ok=True)

    print(f"Created biomedical video pack: {output_dir}")
    for destination_name in FILES.values():
        print(f"- {destination_name}")
    print("- remotion/")


if __name__ == "__main__":
    main()
