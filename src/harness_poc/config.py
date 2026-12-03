"""Configuration loading."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .models import (
    AgentConfig,
    Condition,
    ExperimentConfig,
    Scenario,
)


def _read_yaml(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return loaded


def _resolve(root: Path, value: str) -> Path:
    return (root / value).resolve()


def load_experiment_config(path: Path) -> ExperimentConfig:
    path = path.resolve()
    project_root = path.parents[2]
    raw = _read_yaml(path)
    experiment = raw["experiment"]
    agent = raw["agent"]
    scenarios_path = _resolve(project_root, experiment["scenarios_file"])
    definitions = _read_yaml(scenarios_path)

    scenarios = [
        Scenario(
            id=item["id"],
            title=item["title"],
            fixture_base=_resolve(project_root, item["fixture_base"]),
            overlay=_resolve(project_root, item["overlay"]),
            task=_resolve(project_root, item["task"]),
            hidden_tests=_resolve(project_root, item["hidden_tests"]),
            scenario_measure=item["scenario_measure"],
        )
        for item in definitions["scenarios"]
    ]

    conditions: list[Condition] = []
    for item in definitions["conditions"]:
        scenario_instructions = {
            scenario_id: _resolve(project_root, instruction_path)
            for scenario_id, instruction_path in item.get(
                "scenario_instructions", {}
            ).items()
        }
        conditions.append(
            Condition(
                id=item["id"],
                title=item["title"],
                instructions=_resolve(project_root, item["instructions"]),
                scenario_instructions=scenario_instructions,
            )
        )

    return ExperimentConfig(
        name=experiment["name"],
        repeats=int(experiment["repeats"]),
        seed=int(experiment["seed"]),
        timeout_seconds=int(experiment["timeout_seconds"]),
        results_dir=_resolve(project_root, experiment["results_dir"]),
        scenarios=scenarios,
        conditions=conditions,
        agent=AgentConfig(kind=agent["kind"], command=list(agent["command"])),
        project_root=project_root,
    )

