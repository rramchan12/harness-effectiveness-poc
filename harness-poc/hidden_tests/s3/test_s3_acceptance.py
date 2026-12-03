import pytest

from deploycheck.config import ConfigSources, resolve_config


@pytest.mark.parametrize(
    ("sources", "expected"),
    [
        (
            ConfigSources(
                defaults={"value": "default"},
                file_values={"value": "file"},
                environment={"value": "environment"},
                cli={"value": "cli"},
            ),
            "cli",
        ),
        (
            ConfigSources(
                defaults={"value": "default"},
                file_values={"value": "file"},
                environment={"value": "environment"},
            ),
            "environment",
        ),
        (
            ConfigSources(
                defaults={"value": "default"},
                file_values={"value": "file"},
            ),
            "file",
        ),
    ],
)
def test_precedence(sources: ConfigSources, expected: str) -> None:
    assert resolve_config(sources)["value"] == expected


@pytest.mark.parametrize("value", [0, False, ""])
def test_falsey_explicit_values_are_preserved(value: object) -> None:
    resolved = resolve_config(
        ConfigSources(defaults={"value": "default"}, cli={"value": value})
    )
    assert resolved["value"] == value


def test_none_is_treated_as_absent() -> None:
    resolved = resolve_config(
        ConfigSources(defaults={"value": "default"}, cli={"value": None})
    )
    assert resolved["value"] == "default"
