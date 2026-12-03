from pathlib import Path

from harness_poc.config import load_experiment_config
from harness_poc.matrix import build_matrix


CONFIG = Path("harness-poc/config/experiment.yaml")


def test_matrix_contains_each_condition_for_every_repeat() -> None:
    config = load_experiment_config(CONFIG)
    matrix = build_matrix(config, "test", repeats=3)

    assert len(matrix) == 18
    for scenario in config.scenarios:
        selected = [spec for spec in matrix if spec.scenario.id == scenario.id]
        assert {spec.condition.id for spec in selected} == {"ph", "mh"}
        assert {spec.repeat for spec in selected} == {1, 2, 3}


def test_matrix_is_deterministic() -> None:
    config = load_experiment_config(CONFIG)

    first = build_matrix(config, "test", repeats=2)
    second = build_matrix(config, "test", repeats=2)

    assert first == second

