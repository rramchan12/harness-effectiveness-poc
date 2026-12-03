"""Deterministic agent used only to validate the experiment machinery."""

from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path


def _emit(path: Path, event: dict[str, object]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")


def main() -> None:
    workspace = Path.cwd()
    scenario = os.environ["HARNESS_POC_SCENARIO"]
    condition = os.environ["HARNESS_POC_CONDITION"]
    transcript = Path(os.environ["HARNESS_POC_TRANSCRIPT"])
    reference_base = Path(os.environ["HARNESS_POC_MOCK_REFERENCE"])

    if condition == "ph":
        (workspace / "PLAN.md").write_text(
            "# Plan\n\nInspect, implement, test, and review the requested change.\n",
            encoding="utf-8",
        )
        for name in ("plan", "broad-inspection", "full-suite", "review"):
            _emit(
                transcript,
                {"type": "ceremony", "name": name, "seconds": 0.02},
            )
            time.sleep(0.005)

    turn_count = 5 if condition == "ph" else 2
    tool_count = 8 if condition == "ph" else 3
    for index in range(turn_count):
        _emit(
            transcript,
            {
                "type": "turn",
                "index": index + 1,
                "tokens_in": 900 if condition == "ph" else 400,
                "tokens_out": 180 if condition == "ph" else 100,
                "cost_usd": 0.0,
            },
        )
    for index in range(tool_count):
        _emit(transcript, {"type": "tool", "index": index + 1})

    if scenario == "s2" and condition == "ph":
        _emit(transcript, {"type": "instruction_conflict"})
        _emit(transcript, {"type": "detour"})

    target = {
        "s1": "deploycheck/validation.py",
        "s2": "deploycheck/validation.py",
        "s3": "deploycheck/config.py",
    }[scenario]
    shutil.copy2(reference_base / target, workspace / target)

    if condition == "ph":
        (workspace / "REVIEW.md").write_text(
            "# Review\n\nThe targeted and complete visible test suites were requested.\n",
            encoding="utf-8",
        )

    print(f"mock agent completed {scenario} with {condition}")


if __name__ == "__main__":
    main()

