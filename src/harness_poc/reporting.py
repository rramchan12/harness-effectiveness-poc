"""CSV and Markdown result generation."""

from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Iterable

from .models import JsonObject


RUN_COLUMNS = [
    "run_id",
    "experiment_id",
    "scenario",
    "scenario_title",
    "condition",
    "condition_title",
    "repeat",
    "success",
    "visible_tests_passed",
    "hidden_tests_passed",
    "total_elapsed_seconds",
    "setup_seconds",
    "agent_runtime_seconds",
    "test_seconds",
    "machine_elapsed_seconds",
    "supervision_seconds",
    "review_seconds",
    "turns",
    "tool_calls",
    "retries",
    "failed_actions",
    "tokens_in",
    "tokens_out",
    "cache_read_tokens",
    "cache_write_tokens",
    "model_requests",
    "ai_credits",
    "cost_usd",
    "ceremony_seconds",
    "ceremony_steps",
    "instruction_conflicts",
    "detours",
    "files_changed",
    "diff_lines",
    "scenario_measure",
    "scenario_measure_value",
    "stop_reason",
    "agent_kind",
]


def load_records(results_dir: Path) -> list[JsonObject]:
    records: list[JsonObject] = []
    for path in sorted((results_dir / "raw").glob("*/run.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        timing_path = path.parent / "human-timing.csv"
        supervision = 0.0
        review = 0.0
        if timing_path.exists():
            with timing_path.open(newline="", encoding="utf-8") as handle:
                row = next(csv.DictReader(handle), None)
            if row:
                supervision = float(row.get("supervision_seconds") or 0)
                review = float(row.get("review_seconds") or 0)
        machine_elapsed = float(
            record.get("machine_elapsed_seconds", record["total_elapsed_seconds"])
        )
        record["machine_elapsed_seconds"] = machine_elapsed
        record["supervision_seconds"] = supervision
        record["review_seconds"] = review
        record["total_elapsed_seconds"] = machine_elapsed + supervision + review
        if record["scenario"] == "s1":
            record["scenario_measure_value"] = (
                float(record["setup_seconds"])
                + supervision
                + float(record["ceremony_seconds"])
            ) / float(record["total_elapsed_seconds"])
        records.append(record)
    return records


def _write_runs_csv(path: Path, records: Iterable[JsonObject]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RUN_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)


RATING_COLUMNS = [
    "run_id",
    "rater",
    "scope_discipline_0_4",
    "code_quality_0_4",
    "verification_quality_0_4",
    "avoidable_work_0_4",
    "notes",
]


def _ensure_ratings_csv(path: Path, records: list[JsonObject]) -> None:
    existing: list[dict[str, str]] = []
    if path.exists():
        with path.open(newline="", encoding="utf-8") as handle:
            existing = list(csv.DictReader(handle))
    known_ids = {row["run_id"] for row in existing}
    for record in records:
        if record["run_id"] not in known_ids:
            existing.append({"run_id": str(record["run_id"])})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RATING_COLUMNS)
        writer.writeheader()
        writer.writerows(existing)


def _median(records: list[JsonObject], key: str) -> float:
    return statistics.median(float(record[key]) for record in records)


def _summary(records: list[JsonObject]) -> dict[tuple[str, str], JsonObject]:
    grouped: dict[tuple[str, str], list[JsonObject]] = defaultdict(list)
    for record in records:
        grouped[(str(record["scenario"]), str(record["condition"]))].append(record)

    summaries: dict[tuple[str, str], JsonObject] = {}
    for key, group in grouped.items():
        summaries[key] = {
            "runs": len(group),
            "successful_runs": sum(bool(record["success"]) for record in group),
            "median_time": _median(group, "total_elapsed_seconds"),
            "median_cost": _median(group, "cost_usd"),
            "median_turns": _median(group, "turns"),
            "median_tools": _median(group, "tool_calls"),
            "median_measure": _median(group, "scenario_measure_value"),
            "measure_name": group[0]["scenario_measure"],
            "scenario_title": group[0]["scenario_title"],
        }
    return summaries


def _verdict(ph: JsonObject, mh: JsonObject) -> str:
    ph_rate = int(ph["successful_runs"]) / int(ph["runs"])
    mh_rate = int(mh["successful_runs"]) / int(mh["runs"])
    if ph_rate >= mh_rate + 0.2:
        return "PH achieved higher success"
    if mh_rate >= ph_rate + 0.2:
        return "MH achieved higher success"
    ph_time = float(ph["median_time"])
    mh_time = float(mh["median_time"])
    if ph_time >= mh_time * 1.25:
        return "MH matched success with lower overhead"
    if mh_time >= ph_time * 1.25:
        return "PH matched success with lower overhead"
    return "Mixed / inconclusive"


def _write_report(path: Path, records: list[JsonObject]) -> None:
    summaries = _summary(records)
    mock_only = bool(records) and all(record["agent_kind"] == "mock" for record in records)
    lines = ["# Harness Effectiveness Results", ""]
    if mock_only:
        lines.extend(
            [
                "> **System-validation data only.** These runs use the deterministic "
                "mock agent and do not measure real harness effectiveness.",
                "",
            ]
        )

    lines.extend(
        [
            "## Per-run results",
            "",
            "| Scenario | Run ID | Harness | Success | Total elapsed (s) | "
            "Tokens | Turns / tools | Scenario-specific measure |",
            "|---|---|---|---|---:|---:|---:|---:|",
        ]
    )
    for record in records:
        tokens = int(record["tokens_in"]) + int(record["tokens_out"])
        lines.append(
            f"| {record['scenario_title']} | `{record['run_id']}` | "
            f"{str(record['condition']).upper()} | "
            f"{'Pass' if record['success'] else 'Fail'} | "
            f"{float(record['total_elapsed_seconds']):.3f} | {tokens} | "
            f"{record['turns']} / {record['tool_calls']} | "
            f"{float(record['scenario_measure_value']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Aggregate results",
            "",
            "| Scenario | PH successful runs | MH successful runs | "
            "PH median time (s) | MH median time (s) | "
            "PH median cost | MH median cost | Main finding | Verdict |",
            "|---|---:|---:|---:|---:|---:|---:|---|---|",
        ]
    )
    scenario_ids = sorted({str(record["scenario"]) for record in records})
    for scenario_id in scenario_ids:
        ph = summaries.get((scenario_id, "ph"))
        mh = summaries.get((scenario_id, "mh"))
        if not ph or not mh:
            continue
        finding = (
            f"{ph['measure_name']}: PH {float(ph['median_measure']):.3f}, "
            f"MH {float(mh['median_measure']):.3f}"
        )
        lines.append(
            f"| {ph['scenario_title']} | "
            f"{ph['successful_runs']}/{ph['runs']} | "
            f"{mh['successful_runs']}/{mh['runs']} | "
            f"{float(ph['median_time']):.3f} | "
            f"{float(mh['median_time']):.3f} | "
            f"{float(ph['median_cost']):.4f} | "
            f"{float(mh['median_cost']):.4f} | {finding} | "
            f"{_verdict(ph, mh)} |"
        )

    ph_records = [record for record in records if record["condition"] == "ph"]
    mh_records = [record for record in records if record["condition"] == "mh"]
    if ph_records and mh_records:
        ph_overall = {
            "runs": len(ph_records),
            "successful_runs": sum(bool(record["success"]) for record in ph_records),
            "median_time": _median(ph_records, "total_elapsed_seconds"),
            "median_cost": _median(ph_records, "cost_usd"),
        }
        mh_overall = {
            "runs": len(mh_records),
            "successful_runs": sum(bool(record["success"]) for record in mh_records),
            "median_time": _median(mh_records, "total_elapsed_seconds"),
            "median_cost": _median(mh_records, "cost_usd"),
        }
        lines.append(
            f"| **Overall** | "
            f"{ph_overall['successful_runs']}/{ph_overall['runs']} | "
            f"{mh_overall['successful_runs']}/{mh_overall['runs']} | "
            f"{float(ph_overall['median_time']):.3f} | "
            f"{float(mh_overall['median_time']):.3f} | "
            f"{float(ph_overall['median_cost']):.4f} | "
            f"{float(mh_overall['median_cost']):.4f} | "
            f"Combined across S1-S3 | "
            f"{_verdict(ph_overall, mh_overall)} |"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_reports(results_dir: Path) -> list[JsonObject]:
    results_dir.mkdir(parents=True, exist_ok=True)
    records = load_records(results_dir)
    _write_runs_csv(results_dir / "runs.csv", records)
    _ensure_ratings_csv(results_dir / "ratings.csv", records)
    _write_report(results_dir / "report.md", records)
    return records

