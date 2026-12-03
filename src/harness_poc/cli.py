"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from .config import load_experiment_config
from .matrix import build_matrix
from .ratings import generate_rating_packet, import_ratings
from .reporting import generate_reports
from .runner import execute_experiment


DEFAULT_CONFIG = Path("harness-poc/config/experiment.yaml")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the harness effectiveness PoC")
    subparsers = parser.add_subparsers(dest="command", required=True)

    matrix = subparsers.add_parser("matrix", help="Print the seeded run matrix")
    matrix.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    matrix.add_argument("--repeats", type=int)

    pilot = subparsers.add_parser("pilot", help="Run one repeat per condition")
    pilot.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    pilot.add_argument("--experiment-id")

    run = subparsers.add_parser("run", help="Run the configured experiment")
    run.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    run.add_argument("--repeats", type=int)
    run.add_argument("--experiment-id")

    report = subparsers.add_parser("report", help="Generate CSV and Markdown results")
    report.add_argument("--config", type=Path, default=DEFAULT_CONFIG)

    rating_packet = subparsers.add_parser(
        "rating-packet",
        help="Create a partially blinded qualitative review packet",
    )
    rating_packet.add_argument("--config", type=Path, default=DEFAULT_CONFIG)

    import_rating = subparsers.add_parser(
        "import-ratings",
        help="Map the completed blinded rating form back to run IDs",
    )
    import_rating.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    import_rating.add_argument("--rater", required=True)

    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "matrix":
        config = load_experiment_config(args.config)
        specs = build_matrix(config, "preview", args.repeats)
        print(
            json.dumps(
                [
                    {
                        "run_id": spec.run_id,
                        "scenario": spec.scenario.id,
                        "condition": spec.condition.id,
                        "repeat": spec.repeat,
                        "pair_order": spec.pair_order,
                    }
                    for spec in specs
                ],
                indent=2,
            )
        )
        return

    if args.command in {"pilot", "run"}:
        repeats = 1 if args.command == "pilot" else args.repeats
        experiment_id = args.experiment_id or datetime.now(UTC).strftime(
            "%Y%m%dT%H%M%SZ"
        )
        records = execute_experiment(
            args.config,
            repeats=repeats,
            experiment_id=experiment_id,
        )
        config = load_experiment_config(args.config)
        generate_reports(config.results_dir)
        print(f"completed {len(records)} runs for {experiment_id}")
        return

    config = load_experiment_config(args.config)
    if args.command == "rating-packet":
        count = generate_rating_packet(config.results_dir, seed=config.seed)
        print(f"created rating packet for {count} runs")
        return
    if args.command == "import-ratings":
        count = import_ratings(config.results_dir, args.rater)
        print(f"imported {count} ratings")
        return
    records = generate_reports(config.results_dir)
    print(f"reported {len(records)} runs")


if __name__ == "__main__":
    main()

