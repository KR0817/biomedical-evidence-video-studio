#!/usr/bin/env python3
"""Convert caption JSON to validated UTF-8 SRT."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def timestamp(seconds: float) -> str:
    if seconds < 0:
        raise ValueError("Caption times cannot be negative")
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    whole_seconds, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{millis:03d}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json")
    parser.add_argument("output_srt")
    parser.add_argument("--duration", type=float, help="Reject cues outside this duration")
    parser.add_argument(
        "--trim-overlap",
        action="store_true",
        help="Trim an earlier cue to the next cue start instead of failing",
    )
    args = parser.parse_args()

    source = Path(args.input_json).resolve()
    cues: list[dict[str, Any]] = json.loads(source.read_text(encoding="utf-8"))
    cues = sorted(cues, key=lambda cue: float(cue["start"]))

    normalized: list[dict[str, Any]] = []
    for index, cue in enumerate(cues):
        start = float(cue["start"])
        end = float(cue["end"])
        text = str(cue["text"]).strip()
        if not text:
            raise SystemExit(f"Cue {index + 1} has empty text")
        if end <= start:
            raise SystemExit(f"Cue {index + 1} has end <= start")
        if args.duration is not None and end > args.duration + 0.001:
            raise SystemExit(f"Cue {index + 1} ends after video duration")

        if normalized and start < normalized[-1]["end"]:
            if not args.trim_overlap:
                raise SystemExit(
                    f"Cue {index + 1} overlaps cue {index}; use --trim-overlap"
                )
            normalized[-1]["end"] = start
            if normalized[-1]["end"] <= normalized[-1]["start"]:
                raise SystemExit(f"Trimming would erase cue {index}")

        normalized.append({"start": start, "end": end, "text": text})

    blocks = []
    for index, cue in enumerate(normalized, start=1):
        blocks.append(
            f"{index}\n{timestamp(cue['start'])} --> {timestamp(cue['end'])}\n{cue['text']}"
        )

    destination = Path(args.output_srt).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    print(f"Wrote {len(normalized)} cues: {destination}")


if __name__ == "__main__":
    main()
