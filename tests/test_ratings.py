import csv
import json
from pathlib import Path

from harness_poc.ratings import generate_rating_packet, import_ratings


def test_rating_packet_round_trip(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "run-one"
    raw.mkdir(parents=True)
    (raw / "run.json").write_text(
        json.dumps(
            {
                "run_id": "run-one",
                "scenario": "s1",
                "scenario_title": "Ten-Minute Change",
                "condition": "mh",
                "total_elapsed_seconds": 1,
                "setup_seconds": 0,
                "ceremony_seconds": 0,
            }
        ),
        encoding="utf-8",
    )
    (raw / "diff.patch").write_text("diff", encoding="utf-8")

    assert generate_rating_packet(tmp_path) == 1
    form_path = tmp_path / "rating-form.csv"
    with form_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    rows[0].update(
        {
            "scope_discipline_0_4": "4",
            "code_quality_0_4": "4",
            "verification_quality_0_4": "3",
            "avoidable_work_0_4": "4",
            "notes": "Focused change",
        }
    )
    with form_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    assert import_ratings(tmp_path, "reviewer") == 1
    assert "run-one,reviewer,4,4,3,4,Focused change" in (
        tmp_path / "ratings.csv"
    ).read_text(encoding="utf-8")
