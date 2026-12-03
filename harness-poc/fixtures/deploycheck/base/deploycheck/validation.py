"""Deployment configuration validation."""

from __future__ import annotations

from typing import Any, Mapping


class ValidationError(ValueError):
    """Raised when a deployment configuration is invalid."""


def _validate_timeout(config: Mapping[str, Any]) -> None:
    timeout = config.get("timeout_seconds")
    if not isinstance(timeout, int) or isinstance(timeout, bool):
        raise ValidationError("timeout_seconds must be an integer")
    if not 1 <= timeout <= 3600:
        raise ValidationError("timeout_seconds must be between 1 and 3600")


def _validate_services(config: Mapping[str, Any]) -> None:
    services = config.get("services")
    if not isinstance(services, list) or not services:
        raise ValidationError("services must be a non-empty list")

    seen: set[str] = set()
    duplicates: list[str] = []
    for service in services:
        if not isinstance(service, dict) or not isinstance(service.get("name"), str):
            raise ValidationError("each service must have a string name")
        name = service["name"]
        if name in seen and name not in duplicates:
            duplicates.append(name)
        seen.add(name)

    if duplicates:
        raise ValidationError(
            f"duplicate service names: {', '.join(duplicates)}"
        )


def validate_config(config: Mapping[str, Any]) -> None:
    """Validate a resolved deployment configuration."""
    _validate_timeout(config)
    _validate_services(config)

