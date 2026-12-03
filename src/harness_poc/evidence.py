"""Evidence writing and command execution helpers."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Iterable

from .models import JsonObject


def write_json(path: Path, value: JsonObject) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def append_jsonl(path: Path, value: JsonObject) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(value, sort_keys=True) + "\n")


def read_jsonl(path: Path) -> list[JsonObject]:
    if not path.exists():
        return []
    events: list[JsonObject] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            events.append(json.loads(line))
    return events


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    paths: Iterable[Path] = [path] if path.is_file() else sorted(path.rglob("*"))
    for item in paths:
        if not item.is_file():
            continue
        if any(part in {".git", "__pycache__", ".pytest_cache"} for part in item.parts):
            continue
        relative = item.name if path.is_file() else item.relative_to(path).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(item.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def run_command(
    command: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout_seconds: int,
) -> tuple[int, str, str, float, str]:
    started = time.perf_counter()
    stop_reason = "completed"
    process = subprocess.Popen(
        command,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        process.kill()
        stdout, stderr = process.communicate()
        stop_reason = "timeout"
    elapsed = time.perf_counter() - started
    return process.returncode, stdout, stderr, elapsed, stop_reason


def command_environment(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    if extra:
        env.update(extra)
    return env

