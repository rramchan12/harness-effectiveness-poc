"""DeployCheck command-line interface."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any

import yaml

from .config import ConfigSources, resolve_config
from .validation import ValidationError, validate_config


DEFAULTS: dict[str, Any] = {"timeout_seconds": 300}


def _load_yaml(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ValidationError("configuration root must be a mapping")
    return loaded


def _environment() -> dict[str, Any]:
    values: dict[str, Any] = {}
    if "DEPLOYCHECK_TIMEOUT_SECONDS" in os.environ:
        try:
            values["timeout_seconds"] = int(os.environ["DEPLOYCHECK_TIMEOUT_SECONDS"])
        except ValueError as exc:
            raise ValidationError(
                "DEPLOYCHECK_TIMEOUT_SECONDS must be an integer"
            ) from exc
    return values


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate deployment configuration")
    parser.add_argument("config", type=Path)
    parser.add_argument("--timeout-seconds", type=int)
    return parser


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = resolve_config(
            ConfigSources(
                defaults=DEFAULTS,
                file_values=_load_yaml(args.config),
                environment=_environment(),
                cli={"timeout_seconds": args.timeout_seconds},
            )
        )
        validate_config(config)
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        print(f"invalid: {exc}")
        return 1

    print("valid")
    return 0


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()

