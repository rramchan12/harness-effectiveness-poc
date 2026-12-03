"""Seeded experiment matrix generation."""

from __future__ import annotations

import random

from .models import ExperimentConfig, RunSpec


def build_matrix(
    config: ExperimentConfig,
    experiment_id: str,
    repeats: int | None = None,
) -> list[RunSpec]:
    repeat_count = repeats if repeats is not None else config.repeats
    if repeat_count < 1:
        raise ValueError("repeats must be at least 1")
    if len(config.conditions) != 2:
        raise ValueError("the PoC requires exactly two harness conditions")

    randomizer = random.Random(config.seed)
    specs: list[RunSpec] = []
    first, second = config.conditions

    for scenario in config.scenarios:
        starting_order = randomizer.choice([0, 1])
        pairs: list[list] = []
        for repeat in range(1, repeat_count + 1):
            reverse = (repeat - 1 + starting_order) % 2 == 1
            pairs.append([second, first] if reverse else [first, second])
        randomizer.shuffle(pairs)

        for repeat, pair in enumerate(pairs, start=1):
            for pair_order, condition in enumerate(pair, start=1):
                run_id = (
                    f"{experiment_id}-{scenario.id}-{condition.id}-"
                    f"r{repeat:02d}"
                )
                specs.append(
                    RunSpec(
                        experiment_id=experiment_id,
                        run_id=run_id,
                        scenario=scenario,
                        condition=condition,
                        repeat=repeat,
                        pair_order=pair_order,
                    )
                )
    return specs

