#!/usr/bin/env python3
"""Safely submit, query, download, and audit Dreamina conceptual artwork."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RATIOS = {"21:9", "16:9", "3:2", "4:3", "1:1", "3:4", "2:3", "9:16"}
RESOLUTIONS = {"1k", "2k", "4k"}
MODEL_RESOLUTIONS = {
    "3.0": {"1k", "2k"},
    "3.1": {"1k", "2k"},
    "4.0": {"2k", "4k"},
    "4.1": {"2k", "4k"},
    "4.5": {"2k", "4k"},
    "4.6": {"2k", "4k"},
    "4.7": {"2k", "4k"},
    "5.0": {"2k", "4k"},
    "5.0Pro": {"1k", "2k", "4k"},
}
IMAGE2IMAGE_MODELS = {"4.0", "4.1", "4.5", "4.6", "4.7", "5.0", "5.0Pro"}
GENERATION_OPERATIONS = {"text2image", "image2image"}
DEFAULT_PROJECT_SUBMISSION_ALLOWANCE = 4
DEFAULT_AUTO_MAX_IMAGES = 1
LEDGER_FIELDS = [
    "asset_id",
    "created_at",
    "episode_id",
    "scene_id",
    "purpose",
    "provider",
    "operation",
    "model_version",
    "session_id",
    "ratio",
    "resolution_type",
    "generate_num",
    "prompt_file",
    "prompt_sha256",
    "source_images",
    "submit_id",
    "status",
    "credit_count",
    "counts_toward_allowance",
    "authorization_mode",
    "allowance_limit",
    "allowance_submission_number",
    "local_path",
    "output_sha256",
    "width",
    "height",
    "conceptual_only",
    "ai_label_present",
    "review_decision",
    "task_record",
    "notes",
]


@dataclass
class RunResult:
    command: list[str]
    returncode: int
    stdout: str
    stderr: str
    forced_termination_after_output: bool
    timed_out: bool


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def extract_json(text: str) -> dict[str, Any]:
    decoder = json.JSONDecoder()
    candidates: list[tuple[int, dict[str, Any]]] = []
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            value, end = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            candidates.append((end, value))
    if not candidates:
        raise ValueError("Dreamina did not return a JSON object")
    preferred_keys = {"submit_id", "gen_status", "result_json", "total_credit", "version"}
    preferred = [item for item in candidates if preferred_keys.intersection(item[1])]
    return max(preferred or candidates, key=lambda item: item[0])[1]


def resolve_runner(bash_exe: str | None) -> tuple[str, str]:
    if bash_exe:
        path = Path(bash_exe).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Bash executable not found: {path}")
        return "bash", str(path)

    dreamina = shutil.which("dreamina")
    if dreamina:
        return "direct", dreamina

    candidates = [
        os.environ.get("DREAMINA_BASH"),
        shutil.which("bash"),
        r"C:\Program Files\Git\bin\bash.exe",
        r"D:\Study\Git\bin\bash.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return "bash", str(Path(candidate).resolve())
    raise FileNotFoundError(
        "dreamina is not on PATH and no Git Bash was found; pass --bash-exe"
    )


def terminate_process_tree(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=5,
        )
    else:
        process.terminate()
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=3)


def json_is_complete(text: str) -> bool:
    try:
        value = extract_json(text)
    except ValueError:
        return False
    return bool(
        value.get("version")
        or "total_credit" in value
        or (value.get("submit_id") and value.get("gen_status"))
    )


def cleanup_temp_dir(path: Path) -> None:
    for _ in range(10):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except PermissionError:
            time.sleep(0.2)
    shutil.rmtree(path, ignore_errors=True)


def run_dreamina(
    cli_args: list[str],
    bash_exe: str | None,
    *,
    completion_marker: str | None = None,
    timeout_seconds: int = 15,
) -> RunResult:
    mode, executable = resolve_runner(bash_exe)
    if mode == "direct":
        command = [executable, *cli_args]
    else:
        shell_command = " ".join(shlex.quote(part) for part in ["dreamina", *cli_args])
        command = [executable, "-lc", shell_command]
    creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    forced = False
    timed_out = False
    temp_dir = Path(tempfile.mkdtemp(prefix="dreamina-adapter-"))
    try:
        stdout_path = temp_dir / "stdout.txt"
        stderr_path = Path(temp_dir) / "stderr.txt"
        with stdout_path.open("wb") as stdout_handle, stderr_path.open("wb") as stderr_handle:
            process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=stdout_handle,
                stderr=stderr_handle,
                creationflags=creationflags,
            )
            deadline = time.monotonic() + timeout_seconds
            while process.poll() is None:
                stdout_handle.flush()
                text = stdout_path.read_text(encoding="utf-8", errors="replace")
                complete = (
                    completion_marker in text
                    if completion_marker is not None
                    else json_is_complete(text)
                )
                if complete:
                    try:
                        process.wait(timeout=0.5)
                    except subprocess.TimeoutExpired:
                        terminate_process_tree(process)
                        forced = True
                    break
                if time.monotonic() >= deadline:
                    terminate_process_tree(process)
                    timed_out = True
                    break
                time.sleep(0.1)
        stdout = stdout_path.read_text(encoding="utf-8", errors="replace")
        stderr = stderr_path.read_text(encoding="utf-8", errors="replace")
    finally:
        cleanup_temp_dir(temp_dir)
    return RunResult(
        command=command,
        returncode=int(process.returncode or 0),
        stdout=stdout,
        stderr=stderr,
        forced_termination_after_output=forced,
        timed_out=timed_out,
    )


def json_from_run(result: RunResult, action: str) -> dict[str, Any]:
    try:
        return extract_json(result.stdout)
    except ValueError as exc:
        detail = result.stderr.strip() or result.stdout.strip() or "no diagnostic"
        if result.timed_out:
            detail = f"timeout before a complete response; {detail}"
        raise RuntimeError(
            f"Dreamina {action} failed with exit {result.returncode}: {detail}"
        ) from exc


def require_help_output(result: RunResult) -> None:
    required = ("Usage:", "dreamina text2image", "--resolution_type", "Examples:")
    if all(item in result.stdout for item in required):
        return
    detail = result.stderr.strip() or result.stdout.strip() or "no diagnostic"
    raise RuntimeError(f"Dreamina text2image help was incomplete: {detail}")


def load_prompt(args: argparse.Namespace) -> tuple[str, str]:
    if args.prompt_file:
        path = Path(args.prompt_file).expanduser().resolve()
        prompt = path.read_text(encoding="utf-8").strip()
        return prompt, str(path)
    prompt = (args.prompt or "").strip()
    if not prompt:
        raise ValueError("Provide --prompt or --prompt-file")
    return prompt, ""


def validate_generation(args: argparse.Namespace) -> None:
    if args.ratio not in RATIOS:
        raise ValueError(f"Unsupported ratio: {args.ratio}")
    if args.resolution_type not in RESOLUTIONS:
        raise ValueError(f"Unsupported resolution: {args.resolution_type}")
    if args.model_version not in MODEL_RESOLUTIONS:
        raise ValueError(
            f"Unvalidated model {args.model_version}; refresh from dreamina text2image -h"
        )
    if args.resolution_type not in MODEL_RESOLUTIONS[args.model_version]:
        raise ValueError(
            f"{args.model_version} does not support {args.resolution_type}"
        )
    if not 1 <= args.generate_num <= 10:
        raise ValueError("--generate-num must be from 1 to 10")
    if not 1 <= args.max_images <= 10:
        raise ValueError("--max-images must be from 1 to 10")
    if args.generate_num > args.max_images:
        raise ValueError(
            f"Requested {args.generate_num} images exceeds approved maximum {args.max_images}"
        )
    if args.session < 0:
        raise ValueError("--session must be 0 or a real positive session ID")
    if args.operation == "image2image":
        if args.model_version not in IMAGE2IMAGE_MODELS:
            raise ValueError(f"image2image does not support model {args.model_version}")
        if not args.image:
            raise ValueError("image2image requires at least one --image")
        if len(args.image) > 10:
            raise ValueError("image2image accepts at most ten source images")
        for value in args.image:
            if not Path(value).expanduser().resolve().is_file():
                raise FileNotFoundError(f"Source image not found: {value}")


def build_generation_args(args: argparse.Namespace, prompt: str) -> list[str]:
    cli_args = [args.operation]
    if args.operation == "image2image":
        images = ",".join(
            Path(value).expanduser().resolve().as_posix() for value in args.image
        )
        cli_args.extend(["--images", images])
    cli_args.extend(
        [
            "--prompt",
            prompt,
            "--session",
            str(args.session),
            "--model_version",
            args.model_version,
            "--ratio",
            args.ratio,
            "--resolution_type",
            args.resolution_type,
            "--generate_num",
            str(args.generate_num),
            "--poll",
            str(args.poll),
        ]
    )
    return cli_args


def record_path(output_dir: Path, submit_id: str) -> Path:
    return output_dir / "dreamina-tasks" / f"{submit_id}.json"


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def read_record(output_dir: Path, submit_id: str) -> dict[str, Any]:
    path = record_path(output_dir, submit_id)
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes"}


def record_counts_toward_allowance(record: dict[str, Any]) -> bool:
    if "counts_toward_allowance" in record:
        return truthy(record.get("counts_toward_allowance"))
    return (
        str(record.get("operation") or "") in GENERATION_OPERATIONS
        and bool(record.get("submission_response"))
    )


def allowance_submit_ids(output_dir: Path, ledger: Path) -> set[str]:
    submit_ids: set[str] = set()
    tasks_dir = output_dir / "dreamina-tasks"
    if tasks_dir.is_dir():
        for task_path in tasks_dir.glob("*.json"):
            try:
                record = json.loads(task_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            submit_id = str(record.get("submit_id") or "")
            if submit_id and record_counts_toward_allowance(record):
                submit_ids.add(submit_id)

    if ledger.is_file():
        with ledger.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                submit_id = str(row.get("submit_id") or "")
                explicit_count = str(row.get("counts_toward_allowance") or "").strip()
                counts = (
                    truthy(explicit_count)
                    if explicit_count
                    else str(row.get("operation") or "") in GENERATION_OPERATIONS
                )
                if submit_id and counts:
                    submit_ids.add(submit_id)
    return submit_ids


def allowance_status(output_dir: Path, ledger: Path) -> dict[str, Any]:
    used = len(allowance_submit_ids(output_dir, ledger))
    return {
        "limit": DEFAULT_PROJECT_SUBMISSION_ALLOWANCE,
        "used": used,
        "remaining": max(DEFAULT_PROJECT_SUBMISSION_ALLOWANCE - used, 0),
        "next_submission_requires_extra_approval": (
            used >= DEFAULT_PROJECT_SUBMISSION_ALLOWANCE
        ),
    }


def image_rows(result: dict[str, Any]) -> list[dict[str, Any]]:
    result_json = result.get("result_json") or {}
    images = result_json.get("images") or []
    return [item for item in images if isinstance(item, dict)]


def update_ledger(
    ledger: Path,
    record: dict[str, Any],
    result: dict[str, Any],
    task_record_path: Path,
) -> None:
    submit_id = str(result.get("submit_id") or record.get("submit_id") or "")
    if not submit_id:
        return
    existing: list[dict[str, str]] = []
    if ledger.is_file():
        with ledger.open("r", encoding="utf-8-sig", newline="") as handle:
            existing = [
                row for row in csv.DictReader(handle) if row.get("submit_id") != submit_id
            ]

    images = image_rows(result) or [{}]
    new_rows: list[dict[str, str]] = []
    for index, image in enumerate(images, start=1):
        local_value = str(image.get("path") or "")
        local_path = Path(local_value) if local_value else None
        output_hash = ""
        if local_path and local_path.is_file():
            output_hash = sha256_file(local_path)
        notes = str(result.get("fail_reason") or record.get("download_error") or "")
        new_rows.append(
            {
                "asset_id": f"dreamina-{submit_id[:8]}-{index:02d}",
                "created_at": str(record.get("created_at") or utc_now()),
                "episode_id": str(record.get("episode_id") or ""),
                "scene_id": str(record.get("scene_id") or ""),
                "purpose": str(record.get("purpose") or "conceptual illustration"),
                "provider": "Dreamina CLI",
                "operation": str(record.get("operation") or "unknown"),
                "model_version": str(record.get("model_version") or ""),
                "session_id": str(record.get("session_id") or ""),
                "ratio": str(record.get("ratio") or ""),
                "resolution_type": str(record.get("resolution_type") or ""),
                "generate_num": str(record.get("generate_num") or ""),
                "prompt_file": str(record.get("prompt_file") or ""),
                "prompt_sha256": str(record.get("prompt_sha256") or ""),
                "source_images": ";".join(record.get("source_images") or []),
                "submit_id": submit_id,
                "status": str(result.get("gen_status") or "unknown"),
                "credit_count": str(result.get("credit_count") or ""),
                "counts_toward_allowance": str(
                    record_counts_toward_allowance(record)
                ).lower(),
                "authorization_mode": str(record.get("authorization_mode") or ""),
                "allowance_limit": str(record.get("allowance_limit") or ""),
                "allowance_submission_number": str(
                    record.get("allowance_submission_number") or ""
                ),
                "local_path": str(local_path.resolve()) if local_path else "",
                "output_sha256": output_hash,
                "width": str(image.get("width") or ""),
                "height": str(image.get("height") or ""),
                "conceptual_only": "true",
                "ai_label_present": "unknown",
                "review_decision": "pending",
                "task_record": str(task_record_path.resolve()),
                "notes": notes,
            }
        )

    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=LEDGER_FIELDS)
        writer.writeheader()
        writer.writerows(existing + new_rows)


def download_result(
    submit_id: str, output_dir: Path, bash_exe: str | None
) -> dict[str, Any]:
    cli_args = [
        "query_result",
        f"--submit_id={submit_id}",
        f"--download_dir={output_dir.resolve().as_posix()}",
    ]
    completed = run_dreamina(cli_args, bash_exe, timeout_seconds=30)
    return json_from_run(completed, "query_result")


def command_preflight(args: argparse.Namespace) -> int:
    version_run = run_dreamina(["version"], args.bash_exe, timeout_seconds=8)
    version = json_from_run(version_run, "version")
    credit_run = run_dreamina(["user_credit"], args.bash_exe, timeout_seconds=8)
    credit = json_from_run(credit_run, "user_credit")
    if not version.get("version") or "total_credit" not in credit or not credit.get("vip_level"):
        raise RuntimeError("Dreamina preflight returned incomplete version or account data")
    help_run = run_dreamina(
        ["text2image", "-h"],
        args.bash_exe,
        completion_marker="Examples:",
        timeout_seconds=8,
    )
    require_help_output(help_run)
    print(
        json.dumps(
            {
                "status": "pass",
                "version": version.get("version"),
                "commit": version.get("commit"),
                "total_credit": credit.get("total_credit"),
                "vip_level": credit.get("vip_level"),
                "text2image_help": "available",
                "user_id_persisted": False,
                "headless_cli_termination_handled": any(
                    item.forced_termination_after_output
                    for item in (version_run, credit_run, help_run)
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def command_generate(args: argparse.Namespace) -> int:
    validate_generation(args)
    prompt, prompt_file = load_prompt(args)
    output_dir = Path(args.output_dir).expanduser().resolve()
    ledger = (
        Path(args.ledger).expanduser().resolve()
        if args.ledger
        else output_dir / "generated-asset-ledger.csv"
    )
    allowance = allowance_status(output_dir, ledger)
    multi_image_requires_extra_approval = (
        args.generate_num > DEFAULT_AUTO_MAX_IMAGES
    )
    extra_approval_required = (
        allowance["next_submission_requires_extra_approval"]
        or multi_image_requires_extra_approval
    )
    cli_args = build_generation_args(args, prompt)
    plan = {
        "operation": args.operation,
        "session_id": args.session,
        "model_version": args.model_version,
        "ratio": args.ratio,
        "resolution_type": args.resolution_type,
        "generate_num": args.generate_num,
        "approved_max_images": args.max_images,
        "prompt_sha256": sha256_bytes(prompt.encode("utf-8")),
        "output_dir": str(output_dir),
        "spend_approved": bool(args.approve_spend),
        "extra_spend_approved": bool(args.approve_extra_spend),
        "project_submission_allowance": allowance["limit"],
        "submissions_used": allowance["used"],
        "submissions_remaining": allowance["remaining"],
        "default_allowance_eligible": not extra_approval_required,
        "extra_approval_required": extra_approval_required,
    }
    if not args.approve_spend:
        print(json.dumps({"dry_run": True, **plan}, ensure_ascii=False, indent=2))
        return 0

    if extra_approval_required and not args.approve_extra_spend:
        reasons: list[str] = []
        if allowance["next_submission_requires_extra_approval"]:
            reasons.append(
                f"the default {allowance['limit']}-submission project allowance is exhausted"
            )
        if multi_image_requires_extra_approval:
            reasons.append(
                f"the default allowance permits {DEFAULT_AUTO_MAX_IMAGES} image per submission"
            )
        raise ValueError(
            "; ".join(reasons)
            + "; request explicit approval, then use --approve-extra-spend"
        )

    authorization_mode = (
        "explicit_extra_approval"
        if args.approve_extra_spend
        else "default_four_submission_allowance"
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    completed = run_dreamina(
        cli_args,
        args.bash_exe,
        timeout_seconds=max(args.poll + 30, 60),
    )
    submission = json_from_run(completed, args.operation)
    submit_id = str(submission.get("submit_id") or "")
    if not submit_id:
        raise ValueError("Dreamina response omitted submit_id")

    record = {
        "created_at": utc_now(),
        "submit_id": submit_id,
        "operation": args.operation,
        "episode_id": args.episode_id,
        "scene_id": args.scene_id,
        "purpose": args.purpose,
        "model_version": args.model_version,
        "session_id": args.session,
        "ratio": args.ratio,
        "resolution_type": args.resolution_type,
        "generate_num": args.generate_num,
        "approved_max_images": args.max_images,
        "counts_toward_allowance": True,
        "authorization_mode": authorization_mode,
        "allowance_limit": allowance["limit"],
        "allowance_submission_number": allowance["used"] + 1,
        "prompt": prompt,
        "prompt_file": prompt_file,
        "prompt_sha256": plan["prompt_sha256"],
        "source_images": [
            str(Path(item).expanduser().resolve()) for item in (args.image or [])
        ],
        "conceptual_only": True,
        "automatic_resubmit": False,
        "command": completed.command,
        "forced_termination_after_output": completed.forced_termination_after_output,
        "submission_response": submission,
    }
    latest = submission
    if submission.get("gen_status") == "success":
        try:
            latest = download_result(submit_id, output_dir, args.bash_exe)
        except Exception as exc:  # preserve the successful submission for later query
            record["download_error"] = str(exc)
    record["latest_response"] = latest
    task_path = record_path(output_dir, submit_id)
    write_json(task_path, record)
    update_ledger(ledger, record, latest, task_path)
    print(json.dumps(latest, ensure_ascii=False, indent=2))
    return 0 if latest.get("gen_status") != "fail" else 3


def command_query(args: argparse.Namespace) -> int:
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    record = read_record(output_dir, args.submit_id)
    latest = download_result(args.submit_id, output_dir, args.bash_exe)
    if not record:
        record = {
            "created_at": utc_now(),
            "submit_id": args.submit_id,
            "operation": "unknown",
            "counts_toward_allowance": False,
            "conceptual_only": True,
            "automatic_resubmit": False,
        }
    record["latest_response"] = latest
    task_path = record_path(output_dir, args.submit_id)
    write_json(task_path, record)
    ledger = Path(args.ledger).expanduser().resolve() if args.ledger else output_dir / "generated-asset-ledger.csv"
    update_ledger(ledger, record, latest, task_path)
    print(json.dumps(latest, ensure_ascii=False, indent=2))
    return 0 if latest.get("gen_status") != "fail" else 3


def add_runtime_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--bash-exe",
        help="Git Bash executable when dreamina is not on the Windows PATH",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Dreamina adapter for conceptual biomedical video artwork"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    preflight = subparsers.add_parser("preflight", help="No-cost account and CLI check")
    add_runtime_argument(preflight)
    preflight.set_defaults(func=command_preflight)

    generate = subparsers.add_parser(
        "generate", help="Plan or submit a text2image/image2image task"
    )
    add_runtime_argument(generate)
    generate.add_argument("--operation", choices=("text2image", "image2image"), default="text2image")
    prompt_group = generate.add_mutually_exclusive_group(required=True)
    prompt_group.add_argument("--prompt")
    prompt_group.add_argument("--prompt-file")
    generate.add_argument("--image", action="append", help="Source image for image2image; repeat up to ten times")
    generate.add_argument("--session", type=int, default=0)
    generate.add_argument("--model-version", default="5.0")
    generate.add_argument("--ratio", default="9:16")
    generate.add_argument("--resolution-type", default="2k")
    generate.add_argument("--generate-num", type=int, default=1)
    generate.add_argument("--max-images", type=int, default=1, help="User-approved per-run image ceiling")
    generate.add_argument("--poll", type=int, default=30)
    generate.add_argument("--output-dir", required=True)
    generate.add_argument("--ledger")
    generate.add_argument("--episode-id", default="")
    generate.add_argument("--scene-id", default="")
    generate.add_argument("--purpose", default="conceptual illustration")
    generate.add_argument(
        "--approve-spend",
        action="store_true",
        help=(
            "Execute a point-consuming submission after dry-run; the first four "
            "one-image submissions per project may use the standing allowance"
        ),
    )
    generate.add_argument(
        "--approve-extra-spend",
        action="store_true",
        help=(
            "Attest to explicit user approval for a submission beyond the default "
            "four or for more than one image in a submission"
        ),
    )
    generate.set_defaults(func=command_generate)

    query = subparsers.add_parser("query", help="Query and download an existing task")
    add_runtime_argument(query)
    query.add_argument("--submit-id", required=True)
    query.add_argument("--output-dir", required=True)
    query.add_argument("--ledger")
    query.set_defaults(func=command_query)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except (FileNotFoundError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
