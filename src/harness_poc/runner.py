"""Experiment execution."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from .config import load_experiment_config
from .evidence import (
    append_jsonl,
    command_environment,
    read_jsonl,
    run_command,
    sha256_path,
    write_json,
)
from .matrix import build_matrix
from .models import ExperimentConfig, JsonObject, RunSpec


def _copy_overlay(source: Path, destination: Path) -> None:
    if source.exists():
        shutil.copytree(source, destination, dirs_exist_ok=True)


def _git(command: list[str], cwd: Path) -> str:
    result = subprocess.run(
        ["git", *command],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout


def _initialize_fixture(workspace: Path) -> None:
    (workspace / ".gitignore").write_text(
        "__pycache__/\n.pytest_cache/\n*.py[cod]\n",
        encoding="utf-8",
    )
    _git(["init", "-q"], workspace)
    _git(["config", "user.name", "Harness PoC"], workspace)
    _git(["config", "user.email", "harness-poc@example.invalid"], workspace)
    _git(["add", "."], workspace)
    _git(["commit", "-q", "-m", "Scenario baseline"], workspace)


def _build_prompt(spec: RunSpec) -> str:
    parts = [
        spec.condition.instructions.read_text(encoding="utf-8").rstrip(),
    ]
    scenario_instructions = spec.condition.scenario_instructions.get(
        spec.scenario.id
    )
    if scenario_instructions:
        parts.append(scenario_instructions.read_text(encoding="utf-8").rstrip())
    parts.append(spec.scenario.task.read_text(encoding="utf-8").rstrip())
    return "\n\n---\n\n".join(parts) + "\n"


def _prepare_workspace(
    config: ExperimentConfig,
    spec: RunSpec,
    workspace: Path,
    raw_dir: Path,
) -> float:
    started = time.perf_counter()
    shutil.copytree(spec.scenario.fixture_base, workspace)
    _copy_overlay(spec.scenario.overlay, workspace)
    shutil.copy2(spec.scenario.task, workspace / "TASK.md")
    harness_dir = workspace / ".harness"
    harness_dir.mkdir()
    shutil.copy2(spec.condition.instructions, harness_dir / "INSTRUCTIONS.md")
    scenario_instructions = spec.condition.scenario_instructions.get(
        spec.scenario.id
    )
    if scenario_instructions:
        shutil.copy2(
            scenario_instructions,
            harness_dir / "SCENARIO_INSTRUCTIONS.md",
        )
    (harness_dir / "PROMPT.md").write_text(
        _build_prompt(spec),
        encoding="utf-8",
    )
    write_json(
        harness_dir / "RUN.json",
        {
            "run_id": spec.run_id,
            "scenario": spec.scenario.id,
            "condition": spec.condition.id,
        },
    )
    _initialize_fixture(workspace)
    append_jsonl(
        raw_dir / "events.jsonl",
        {"type": "workspace_prepared", "at": datetime.now(UTC).isoformat()},
    )
    return time.perf_counter() - started


def _format_command(command: list[str], values: dict[str, str]) -> list[str]:
    return [part.format(**values) for part in command]


def _run_tests(
    workspace: Path,
    test_path: Path,
    output_path: Path,
) -> tuple[int, float]:
    env = command_environment(
        {
            "PYTHONPATH": str(workspace),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
    )
    code, stdout, stderr, elapsed, _ = run_command(
        [sys.executable, "-m", "pytest", str(test_path), "-q"],
        cwd=workspace,
        env=env,
        timeout_seconds=300,
    )
    output_path.write_text(stdout + stderr, encoding="utf-8")
    return code, elapsed


def _capture_diff(workspace: Path, output_path: Path) -> tuple[list[str], int]:
    diff = _git(["diff", "--binary"], workspace)
    status = _git(["status", "--porcelain"], workspace).splitlines()
    changed_files: list[str] = []
    for line in status:
        relative = line[3:]
        changed_files.append(relative)
        path = workspace / relative
        if line.startswith("??") and path.is_file():
            diff += (
                f"\n--- /dev/null\n+++ b/{relative.replace(chr(92), '/')}\n"
                + path.read_text(encoding="utf-8", errors="replace")
            )
    output_path.write_text(diff, encoding="utf-8")
    diff_lines = sum(
        1
        for line in diff.splitlines()
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))
    )
    return changed_files, diff_lines


def _transcript_metrics(events: list[JsonObject]) -> JsonObject:
    native_turns = sum(event.get("type") == "assistant.turn_start" for event in events)
    starts = [
        event for event in events if event.get("type") == "tool.execution_start"
    ]
    completes = {
        event.get("data", {}).get("toolCallId"): event
        for event in events
        if event.get("type") == "tool.execution_complete"
        and isinstance(event.get("data"), dict)
    }
    native_tool_starts = len(starts)
    native_tool_requests = sum(
        len(event.get("data", {}).get("toolRequests", []))
        for event in events
        if event.get("type") == "assistant.message"
        and isinstance(event.get("data"), dict)
    )
    native_tools = native_tool_starts or native_tool_requests
    call_signatures: list[str] = []
    ceremony_seconds = 0.0
    ceremony_steps = 0
    failed_actions = 0
    legacy_detours = 0
    legacy_markers = (
        "requirements-dev.txt",
        "requirements/test.txt",
        "scripts/bootstrap.py",
        "tests/unit",
        "tests/validation",
        "test/validators",
        "tox -e py311",
        "changelog.md",
    )
    for event in starts:
        data = event.get("data", {})
        if not isinstance(data, dict):
            continue
        tool_call_id = data.get("toolCallId")
        arguments = data.get("arguments", "")
        arguments_text = (
            json.dumps(arguments, sort_keys=True)
            if not isinstance(arguments, str)
            else arguments
        )
        call_signatures.append(
            f"{data.get('toolName')}:{arguments_text.strip()}"
        )
        lowered = arguments_text.lower()
        if "plan.md" in lowered or "review.md" in lowered:
            ceremony_steps += 1
            completed = completes.get(tool_call_id)
            if completed:
                try:
                    started_at = datetime.fromisoformat(
                        str(event["timestamp"]).replace("Z", "+00:00")
                    )
                    completed_at = datetime.fromisoformat(
                        str(completed["timestamp"]).replace("Z", "+00:00")
                    )
                    ceremony_seconds += (
                        completed_at - started_at
                    ).total_seconds()
                except (KeyError, ValueError):
                    pass
        if any(marker in lowered for marker in legacy_markers):
            legacy_detours += 1
        completed = completes.get(tool_call_id)
        if completed and completed.get("data", {}).get("success") is False:
            failed_actions += 1
    signature_counts = Counter(call_signatures)
    retries = sum(count - 1 for count in signature_counts.values() if count > 1)

    explicit_ceremony_seconds = sum(
        float(event.get("seconds", 0))
        for event in events
        if event.get("type") == "ceremony"
    )
    explicit_ceremony_steps = sum(
        event.get("type") == "ceremony" for event in events
    )
    explicit_conflicts = sum(
        event.get("type") == "instruction_conflict" for event in events
    )
    explicit_detours = sum(event.get("type") == "detour" for event in events)
    return {
        "turns": sum(event.get("type") == "turn" for event in events)
        or native_turns,
        "tool_calls": sum(event.get("type") == "tool" for event in events)
        or native_tools,
        "tokens_in": sum(int(event.get("tokens_in", 0)) for event in events),
        "tokens_out": sum(int(event.get("tokens_out", 0)) for event in events),
        "cost_usd": sum(float(event.get("cost_usd", 0)) for event in events),
        "ceremony_seconds": explicit_ceremony_seconds or ceremony_seconds,
        "ceremony_steps": explicit_ceremony_steps or ceremony_steps,
        "instruction_conflicts": explicit_conflicts or legacy_detours,
        "detours": explicit_detours or (failed_actions + legacy_detours),
        "failed_actions": failed_actions,
        "retries": retries,
    }


def _usage_metrics(path: Path) -> JsonObject:
    if not path.exists():
        return {}
    usage = json.loads(path.read_text(encoding="utf-8"))
    model_metrics = usage.get("modelMetrics", {})
    input_tokens = 0
    output_tokens = 0
    cache_read_tokens = 0
    cache_write_tokens = 0
    request_count = 0
    for model in model_metrics.values():
        model_usage = model.get("usage", {})
        requests = model.get("requests", {})
        input_tokens += int(model_usage.get("inputTokens", 0))
        output_tokens += int(model_usage.get("outputTokens", 0))
        cache_read_tokens += int(model_usage.get("cacheReadTokens", 0))
        cache_write_tokens += int(model_usage.get("cacheWriteTokens", 0))
        request_count += int(requests.get("count", 0))
    ai_credits = float(usage.get("totalNanoAiu", 0)) / 1_000_000_000
    return {
        "tokens_in": input_tokens,
        "tokens_out": output_tokens,
        "cache_read_tokens": cache_read_tokens,
        "cache_write_tokens": cache_write_tokens,
        "model_requests": request_count,
        "ai_credits": ai_credits,
        "cost_usd": ai_credits / 100,
        "selected_model": usage.get("currentModel"),
    }


def _scenario_measure(
    spec: RunSpec,
    metrics: JsonObject,
    setup_seconds: float,
    runtime_seconds: float,
    test_seconds: float,
) -> float:
    total = setup_seconds + runtime_seconds + test_seconds
    if spec.scenario.id == "s1":
        return (
            (setup_seconds + float(metrics["ceremony_seconds"])) / total
            if total
            else 0.0
        )
    if spec.scenario.id == "s2":
        return float(
            int(metrics["instruction_conflicts"]) + int(metrics["detours"])
        )
    return float(metrics["ceremony_steps"])


def execute_run(config: ExperimentConfig, spec: RunSpec) -> JsonObject:
    run_started_at = datetime.now(UTC).isoformat()
    raw_dir = config.results_dir / "raw" / spec.run_id
    workspace = config.results_dir / "work" / spec.run_id
    if raw_dir.exists() or workspace.exists():
        raise FileExistsError(f"run already exists: {spec.run_id}")
    raw_dir.mkdir(parents=True)
    workspace.parent.mkdir(parents=True, exist_ok=True)

    setup_seconds = _prepare_workspace(config, spec, workspace, raw_dir)
    transcript_path = raw_dir / "transcript.jsonl"
    prompt_path = workspace / ".harness" / "PROMPT.md"
    command = _format_command(
        config.agent.command,
        {
            "workspace": str(workspace),
            "prompt_file": str(prompt_path),
            "task_file": str(workspace / "TASK.md"),
            "run_id": spec.run_id,
            "usage_file": str(raw_dir / "usage.json"),
            "transcript_file": str(transcript_path),
        },
    )
    extra_env = {
        "HARNESS_POC_RUN_ID": spec.run_id,
        "HARNESS_POC_SCENARIO": spec.scenario.id,
        "HARNESS_POC_CONDITION": spec.condition.id,
        "HARNESS_POC_PROMPT": str(prompt_path),
        "HARNESS_POC_TRANSCRIPT": str(transcript_path),
    }
    if config.agent.kind == "mock":
        extra_env["HARNESS_POC_MOCK_REFERENCE"] = str(
            spec.scenario.fixture_base
        )
    append_jsonl(
        raw_dir / "events.jsonl",
        {
            "type": "agent_started",
            "at": datetime.now(UTC).isoformat(),
            "command": command,
        },
    )
    exit_code, stdout, stderr, runtime_seconds, stop_reason = run_command(
        command,
        cwd=workspace,
        env=command_environment(extra_env),
        timeout_seconds=config.timeout_seconds,
    )
    (raw_dir / "agent-stdout.txt").write_text(stdout, encoding="utf-8")
    (raw_dir / "agent-stderr.txt").write_text(stderr, encoding="utf-8")
    if config.agent.kind == "copilot-cli":
        transcript_path.write_text(stdout, encoding="utf-8")
    append_jsonl(
        raw_dir / "events.jsonl",
        {
            "type": "agent_finished",
            "at": datetime.now(UTC).isoformat(),
            "exit_code": exit_code,
            "stop_reason": stop_reason,
        },
    )

    visible_code, visible_seconds = _run_tests(
        workspace,
        workspace / "tests",
        raw_dir / "visible-tests.txt",
    )
    hidden_code, hidden_seconds = _run_tests(
        workspace,
        spec.scenario.hidden_tests,
        raw_dir / "hidden-tests.txt",
    )
    changed_files, diff_lines = _capture_diff(
        workspace,
        raw_dir / "diff.patch",
    )
    transcript_events = read_jsonl(transcript_path)
    transcript_metrics = _transcript_metrics(transcript_events)
    usage_metrics = _usage_metrics(raw_dir / "usage.json")
    transcript_metrics.update(usage_metrics)
    test_seconds = visible_seconds + hidden_seconds
    total_elapsed = setup_seconds + runtime_seconds + test_seconds
    scenario_measure_value = _scenario_measure(
        spec,
        transcript_metrics,
        setup_seconds,
        runtime_seconds,
        test_seconds,
    )

    manifest = {
        "experiment_id": spec.experiment_id,
        "run_id": spec.run_id,
        "scenario": spec.scenario.id,
        "scenario_title": spec.scenario.title,
        "condition": spec.condition.id,
        "condition_title": spec.condition.title,
        "repeat": spec.repeat,
        "pair_order": spec.pair_order,
        "agent_kind": config.agent.kind,
        "agent_command": command,
        "seed": config.seed,
        "timeout_seconds": config.timeout_seconds,
        "fixture_hash": sha256_path(spec.scenario.fixture_base),
        "overlay_hash": sha256_path(spec.scenario.overlay),
        "task_hash": sha256_path(spec.scenario.task),
        "instructions_hash": sha256_path(spec.condition.instructions),
        "started_at": run_started_at,
    }
    write_json(raw_dir / "manifest.json", manifest)
    with (raw_dir / "human-timing.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["run_id", "supervision_seconds", "review_seconds", "notes"])
        writer.writerow([spec.run_id, "", "", ""])

    record: JsonObject = {
        **manifest,
        "agent_exit_code": exit_code,
        "stop_reason": stop_reason,
        "visible_tests_passed": visible_code == 0,
        "hidden_tests_passed": hidden_code == 0,
        "success": hidden_code == 0,
        "setup_seconds": round(setup_seconds, 6),
        "agent_runtime_seconds": round(runtime_seconds, 6),
        "test_seconds": round(test_seconds, 6),
        "machine_elapsed_seconds": round(total_elapsed, 6),
        "supervision_seconds": 0.0,
        "review_seconds": 0.0,
        "total_elapsed_seconds": round(total_elapsed, 6),
        "changed_files": changed_files,
        "files_changed": len(changed_files),
        "diff_lines": diff_lines,
        "scenario_measure": spec.scenario.scenario_measure,
        "scenario_measure_value": round(scenario_measure_value, 6),
        **transcript_metrics,
    }
    write_json(raw_dir / "run.json", record)
    return record


def execute_experiment(
    config_path: Path,
    repeats: int | None = None,
    experiment_id: str | None = None,
) -> list[JsonObject]:
    config = load_experiment_config(config_path)
    selected_id = experiment_id or datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    specs = build_matrix(config, selected_id, repeats)
    records: list[JsonObject] = []
    for spec in specs:
        records.append(execute_run(config, spec))
    return records

