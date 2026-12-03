"""Data models used by the experiment runner."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    fixture_base: Path
    overlay: Path
    task: Path
    hidden_tests: Path
    scenario_measure: str


@dataclass(frozen=True)
class Condition:
    id: str
    title: str
    instructions: Path
    scenario_instructions: dict[str, Path] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentConfig:
    kind: str
    command: list[str]


@dataclass(frozen=True)
class ExperimentConfig:
    name: str
    repeats: int
    seed: int
    timeout_seconds: int
    results_dir: Path
    scenarios: list[Scenario]
    conditions: list[Condition]
    agent: AgentConfig
    project_root: Path


@dataclass(frozen=True)
class RunSpec:
    experiment_id: str
    run_id: str
    scenario: Scenario
    condition: Condition
    repeat: int
    pair_order: int


JsonObject = dict[str, Any]

