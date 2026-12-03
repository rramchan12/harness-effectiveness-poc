"""Partially blinded qualitative rating packet generation."""

from __future__ import annotations

import csv
import random
import shutil
from pathlib import Path

from .reporting import RATING_COLUMNS, load_records


FORM_COLUMNS = [
    "blind_id",
    "scenario",
    "scope_discipline_0_4",
    "code_quality_0_4",
    "verification_quality_0_4",
    "avoidable_work_0_4",
    "notes",
]


def generate_rating_packet(results_dir: Path, seed: int = 20261203) -> int:
    records = load_records(results_dir)
    randomizer = random.Random(seed)
    randomizer.shuffle(records)

    packet_dir = results_dir / "rating-packet"
    packet_dir.mkdir(parents=True, exist_ok=True)
    map_rows: list[dict[str, str]] = []
    form_rows: list[dict[str, str]] = []

    for index, record in enumerate(records, start=1):
        blind_id = f"R{index:03d}"
        run_dir = results_dir / "raw" / str(record["run_id"])
        review_dir = packet_dir / blind_id
        review_dir.mkdir(exist_ok=True)
        for name in ("diff.patch", "visible-tests.txt", "hidden-tests.txt"):
            source = run_dir / name
            if source.exists():
                shutil.copy2(source, review_dir / name)
        (review_dir / "README.md").write_text(
            f"# {blind_id}\n\n"
            f"Scenario: {record['scenario_title']}\n\n"
            "Review the diff and test evidence without looking up the run ID or "
            "harness condition. Enter ratings in `rating-form.csv`.\n",
            encoding="utf-8",
        )
        map_rows.append(
            {
                "blind_id": blind_id,
                "run_id": str(record["run_id"]),
                "scenario": str(record["scenario"]),
                "condition": str(record["condition"]),
            }
        )
        form_rows.append(
            {
                "blind_id": blind_id,
                "scenario": str(record["scenario_title"]),
            }
        )

    with (results_dir / "rating-map.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["blind_id", "run_id", "scenario", "condition"],
        )
        writer.writeheader()
        writer.writerows(map_rows)

    with (results_dir / "rating-form.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=FORM_COLUMNS)
        writer.writeheader()
        writer.writerows(form_rows)
    return len(records)


def import_ratings(results_dir: Path, rater: str) -> int:
    with (results_dir / "rating-map.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        mapping = {
            row["blind_id"]: row["run_id"] for row in csv.DictReader(handle)
        }
    with (results_dir / "rating-form.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        form_rows = list(csv.DictReader(handle))

    rows: list[dict[str, str]] = []
    for row in form_rows:
        rows.append(
            {
                "run_id": mapping[row["blind_id"]],
                "rater": rater,
                "scope_discipline_0_4": row["scope_discipline_0_4"],
                "code_quality_0_4": row["code_quality_0_4"],
                "verification_quality_0_4": row[
                    "verification_quality_0_4"
                ],
                "avoidable_work_0_4": row["avoidable_work_0_4"],
                "notes": row["notes"],
            }
        )

    with (results_dir / "ratings.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=RATING_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)

