#!/usr/bin/env python3
"""Validate that timed captions reproduce the approved narration without overlap."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


TIMECODE = re.compile(
    r"^\s*(?:\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{3}\s+-->\s+"
    r"(?:\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{3}"
)
PUNCTUATION = re.compile(r"[\s\u3000，。！？；：、,.!?;:'\"“”‘’（）()\[\]【】《》<>·—–\-_/+＋]")


def read_caption_json(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise SystemExit("Caption JSON must contain a list")
    return payload


def read_transcript(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, list):
            return "".join(str(item["text"]) for item in payload)
        raise SystemExit("Transcript JSON must contain a list of cues")
    if suffix in {".vtt", ".srt"}:
        text_lines = []
        for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
            line = raw_line.strip()
            if not line or line.upper() == "WEBVTT" or line.isdigit() or TIMECODE.match(line):
                continue
            text_lines.append(re.sub(r"<[^>]+>", "", line))
        return "".join(text_lines)
    return path.read_text(encoding="utf-8-sig")


def normalize(text: str) -> str:
    return PUNCTUATION.sub("", unicodedata.normalize("NFKC", text)).casefold()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reject caption summaries, overlaps, invalid cues, and transcript drift."
    )
    parser.add_argument("captions_json")
    parser.add_argument("approved_transcript")
    parser.add_argument(
        "--aliases",
        help="Optional JSON object mapping display notation to spoken transcript notation",
    )
    parser.add_argument("--duration", type=float, help="Reject cues outside this duration")
    parser.add_argument(
        "--max-cue-seconds",
        type=float,
        default=5.0,
        help="Maximum duration of one burned-in subtitle cue (default: 5.0)",
    )
    args = parser.parse_args()

    cues = read_caption_json(Path(args.captions_json).resolve())
    if not cues:
        raise SystemExit("No caption cues found")

    errors: list[str] = []
    previous_start = -1.0
    previous_end = -1.0
    display_text_parts: list[str] = []

    for index, cue in enumerate(cues, start=1):
        try:
            start = float(cue["start"])
            end = float(cue["end"])
            text = str(cue["text"]).strip()
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"Cue {index}: malformed cue ({exc})")
            continue

        if not text:
            errors.append(f"Cue {index}: empty text")
        if start < 0:
            errors.append(f"Cue {index}: negative start")
        if end <= start:
            errors.append(f"Cue {index}: end <= start")
        if start < previous_start:
            errors.append(f"Cue {index}: cues are not ordered")
        if start < previous_end:
            errors.append(
                f"Cue {index - 1}-{index}: overlap {(previous_end - start) * 1000:.0f} ms"
            )
        if end - start > args.max_cue_seconds + 0.001:
            errors.append(
                f"Cue {index}: duration {end - start:.3f}s exceeds "
                f"{args.max_cue_seconds:.3f}s"
            )
        if args.duration is not None and end > args.duration + 0.001:
            errors.append(f"Cue {index}: ends after program duration")

        previous_start = start
        previous_end = end
        display_text_parts.append(text)

    display_text = "".join(display_text_parts)
    if args.aliases:
        aliases = json.loads(Path(args.aliases).resolve().read_text(encoding="utf-8"))
        if not isinstance(aliases, dict):
            raise SystemExit("Alias file must contain a JSON object")
        for display, spoken in aliases.items():
            display_text = display_text.replace(str(display), str(spoken))

    approved_text = read_transcript(Path(args.approved_transcript).resolve())
    display_normalized = normalize(display_text)
    approved_normalized = normalize(approved_text)
    if display_normalized != approved_normalized:
        mismatch = next(
            (
                index
                for index, (left, right) in enumerate(
                    zip(display_normalized, approved_normalized)
                )
                if left != right
            ),
            min(len(display_normalized), len(approved_normalized)),
        )
        errors.append(
            "Caption text does not reproduce the approved transcript "
            f"(first normalized mismatch near character {mismatch + 1}; "
            f"caption length {len(display_normalized)}, "
            f"transcript length {len(approved_normalized)})"
        )

    if errors:
        print("CAPTION_SYNC_FAIL")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print(
        "CAPTION_SYNC_OK "
        f"cues={len(cues)} transcript_chars={len(approved_normalized)} "
        f"last_end={previous_end:.3f}s"
    )


if __name__ == "__main__":
    main()
