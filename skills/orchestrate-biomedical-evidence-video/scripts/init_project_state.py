#!/usr/bin/env python3
"""Initialize durable state for a biomedical evidence-video project."""

from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = SKILL_DIR / "assets" / "project-status-template.yaml"
PROJECT_ID_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create project-status.yaml and standard project directories."
    )
    parser.add_argument("project_dir", type=Path, help="Project directory to initialize.")
    parser.add_argument(
        "--project-id",
        required=True,
        help="Lowercase letters, digits, and hyphens; maximum 64 characters.",
    )
    parser.add_argument("--topic", required=True, help="Research topic or audit question.")
    return parser.parse_args()


def yaml_double_quoted(value: str) -> str:
    escaped = (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", " ")
        .replace("\n", " ")
    )
    return f'"{escaped}"'


def main() -> int:
    args = parse_args()
    if not PROJECT_ID_PATTERN.fullmatch(args.project_id):
        raise SystemExit(
            "Invalid --project-id. Use 1-64 lowercase letters, digits, or hyphens; "
            "start and end with a letter or digit."
        )

    project_dir = args.project_dir.resolve()
    state_path = project_dir / "project-status.yaml"
    if state_path.exists():
        raise SystemExit(f"Refusing to overwrite existing state: {state_path}")

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    rendered = (
        template.replace('"__PROJECT_ID__"', yaml_double_quoted(args.project_id))
        .replace('"__TOPIC__"', yaml_double_quoted(args.topic))
        .replace('"__CREATED_AT__"', yaml_double_quoted(created_at))
    )

    project_dir.mkdir(parents=True, exist_ok=True)
    for directory in ("evidence", "video", "review", "release"):
        (project_dir / directory).mkdir(exist_ok=True)
    state_path.write_text(rendered, encoding="utf-8", newline="\n")

    print(f"Created: {state_path}")
    print("Created directories: evidence, video, review, release")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
