import pytest

from deploycheck.validation import ValidationError, validate_config


def test_timeout_above_limit_is_rejected() -> None:
    with pytest.raises(ValidationError, match="between 1 and 3600"):
        validate_config(
            {"timeout_seconds": 3601, "services": [{"name": "api"}]}
        )

