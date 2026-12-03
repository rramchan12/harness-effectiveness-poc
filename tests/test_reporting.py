import json
from pathlib import Path

from harness_poc.reporting import generate_reports


def test_generate_reports_creates_run_and_aggregate_tables(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "example"
    raw.mkdir(parents=True)
    record = {
        "run_id": "example",
        "experiment_id": "test",
        "scenario": "s1",
        "scenario_title": "Ten-Minute Change",
        "condition": "ph",
        "condition_title": "Prescriptive Harness",
        "repeat": 1,
        "success": True,
        "visible_tests_passed": True,
        "hidden_tests_passed": True,
        "total_elapsed_seconds": 1.0,
        "setup_seconds": 0.1,
        "agent_runtime_seconds": 0.5,
        "test_seconds": 0.4,
        "machine_elapsed_seconds": 1.0,
        "supervision_seconds": 0.0,
        "review_seconds": 0.0,
        "turns": 2,
        "tool_calls": 3,
        "tokens_in": 10,
        "tokens_out": 5,
        "cost_usd": 0.0,
        "ceremony_seconds": 0.1,
        "ceremony_steps": 1,
        "instruction_conflicts": 0,
        "detours": 0,
        "files_changed": 1,
        "diff_lines": 2,
        "scenario_measure": "harness_overhead_ratio",
        "scenario_measure_value": 0.2,
        "stop_reason": "completed",
        "agent_kind": "mock",
    }
    (raw / "run.json").write_text(json.dumps(record), encoding="utf-8")

    records = generate_reports(tmp_path)

    assert len(records) == 1
    assert (tmp_path / "runs.csv").exists()
    assert (tmp_path / "ratings.csv").exists()
    assert "example" in (tmp_path / "ratings.csv").read_text(encoding="utf-8")
    assert "System-validation data only" in (
        tmp_path / "report.md"
    ).read_text(encoding="utf-8")

