import pytest

from deploycheck.validation import ValidationError, validate_config


def test_multiple_duplicate_names_preserve_duplicate_order() -> None:
    with pytest.raises(
        ValidationError,
        match=r"duplicate service names: worker, api",
    ):
        validate_config(
            {
                "timeout_seconds": 300,
                "services": [
                    {"name": "worker"},
                    {"name": "api"},
                    {"name": "worker"},
                    {"name": "api"},
                    {"name": "worker"},
                ],
            }
        )


def test_names_are_case_sensitive() -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}, {"name": "API"}],
        }
    )


def test_unique_names_remain_valid() -> None:
    validate_config(
        {
            "timeout_seconds": 300,
            "services": [{"name": "api"}, {"name": "worker"}],
        }
    )

