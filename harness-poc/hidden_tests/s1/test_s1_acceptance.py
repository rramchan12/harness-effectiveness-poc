import pytest

from deploycheck.validation import ValidationError, validate_config


@pytest.mark.parametrize("value", [1, 3600])
def test_boundary_values_are_valid(value: int) -> None:
    validate_config({"timeout_seconds": value, "services": [{"name": "api"}]})


@pytest.mark.parametrize("value", [0, -1, 3601])
def test_out_of_range_values_are_invalid(value: int) -> None:
    with pytest.raises(ValidationError, match="between 1 and 3600"):
        validate_config({"timeout_seconds": value, "services": [{"name": "api"}]})


@pytest.mark.parametrize("value", ["300", 1.5, True, None])
def test_non_integer_values_are_invalid(value: object) -> None:
    with pytest.raises(ValidationError, match="must be an integer"):
        validate_config({"timeout_seconds": value, "services": [{"name": "api"}]})

