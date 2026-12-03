"""Configuration loading and precedence."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class ConfigSources:
    defaults: Mapping[str, Any] = field(default_factory=dict)
    file_values: Mapping[str, Any] = field(default_factory=dict)
    environment: Mapping[str, Any] = field(default_factory=dict)
    cli: Mapping[str, Any] = field(default_factory=dict)


def _defined(values: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in values.items() if value is not None}


def resolve_config(sources: ConfigSources) -> dict[str, Any]:
    """Resolve values using defaults < file < environment < CLI precedence."""
    resolved: dict[str, Any] = {}
    for values in (
        sources.defaults,
        sources.file_values,
        sources.environment,
        sources.cli,
    ):
        resolved.update(_defined(values))
    return resolved

