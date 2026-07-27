#!/usr/bin/env python3
"""Validate publication-video streams, geometry, duration, packets, and loudness."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any


def executable(explicit: str | None, name: str) -> str:
    candidate = explicit or shutil.which(name)
    if not candidate:
        raise SystemExit(f"{name} was not found; pass --{name}")
    return candidate


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, check=False)


def parse_fps(value: str) -> float:
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError):
        return 0.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("--ffprobe")
    parser.add_argument("--ffmpeg")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--duration-tolerance", type=float, default=0.15)
    parser.add_argument("--no-require-audio", action="store_true")
    parser.add_argument("--scan-packets", action="store_true")
    parser.add_argument("--measure-loudness", action="store_true")
    parser.add_argument("--json-out")
    args = parser.parse_args()

    video = Path(args.video).resolve()
    if not video.is_file():
        raise SystemExit(f"Video not found: {video}")

    ffprobe = executable(args.ffprobe, "ffprobe")
    probe_command = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration,size,bit_rate",
        "-show_entries",
        "stream=index,codec_name,codec_type,width,height,r_frame_rate,sample_rate,channels",
        "-of",
        "json",
        str(video),
    ]
    probe = run(probe_command)
    if probe.returncode:
        raise SystemExit(probe.stderr.strip() or "ffprobe failed")
    payload: dict[str, Any] = json.loads(probe.stdout)

    streams = payload.get("streams", [])
    video_streams = [item for item in streams if item.get("codec_type") == "video"]
    audio_streams = [item for item in streams if item.get("codec_type") == "audio"]
    errors: list[str] = []

    if len(video_streams) != 1:
        errors.append(f"Expected one video stream, found {len(video_streams)}")
    else:
        stream = video_streams[0]
        if stream.get("width") != args.width or stream.get("height") != args.height:
            errors.append(
                f"Expected {args.width}x{args.height}, found "
                f"{stream.get('width')}x{stream.get('height')}"
            )
        actual_fps = parse_fps(str(stream.get("r_frame_rate", "0/1")))
        if abs(actual_fps - args.fps) > 0.01:
            errors.append(f"Expected {args.fps} fps, found {actual_fps:.3f}")

    if not args.no_require_audio and len(audio_streams) != 1:
        errors.append(f"Expected one audio stream, found {len(audio_streams)}")

    duration = float(payload.get("format", {}).get("duration", 0))
    if args.duration is not None and abs(duration - args.duration) > args.duration_tolerance:
        errors.append(
            f"Expected duration {args.duration:.3f}s ± {args.duration_tolerance:.3f}s, "
            f"found {duration:.3f}s"
        )

    report: dict[str, Any] = {
        "file": str(video),
        "probe": payload,
        "packet_scan": None,
        "loudness": None,
        "errors": errors,
    }

    if args.scan_packets or args.measure_loudness:
        ffmpeg = executable(args.ffmpeg, "ffmpeg")
        null_sink = "NUL" if os.name == "nt" else "/dev/null"

        if args.scan_packets:
            packet = run(
                [
                    ffmpeg,
                    "-v",
                    "error",
                    "-i",
                    str(video),
                    "-map",
                    "0",
                    "-c",
                    "copy",
                    "-f",
                    "null",
                    null_sink,
                ]
            )
            report["packet_scan"] = {
                "ok": packet.returncode == 0,
                "stderr": packet.stderr.strip(),
            }
            if packet.returncode:
                errors.append("Packet scan failed")

        if args.measure_loudness:
            loudness = run(
                [
                    ffmpeg,
                    "-hide_banner",
                    "-i",
                    str(video),
                    "-vn",
                    "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                    "-f",
                    "null",
                    null_sink,
                ]
            )
            matches = re.findall(r"\{\s*\"input_i\".*?\}", loudness.stderr, re.DOTALL)
            if matches:
                report["loudness"] = json.loads(matches[-1])
            else:
                report["loudness"] = {"error": "Could not parse loudness output"}
                errors.append("Loudness measurement failed")

    report["ok"] = not errors
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        destination = Path(args.json_out).resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
    print(rendered)
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
