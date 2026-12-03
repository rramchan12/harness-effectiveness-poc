from deploycheck.config import ConfigSources, resolve_config


def test_cli_has_highest_precedence() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"timeout_seconds": 100},
            file_values={"timeout_seconds": 200},
            environment={"timeout_seconds": 300},
            cli={"timeout_seconds": 400},
        )
    )

    assert resolved["timeout_seconds"] == 400


def test_falsey_values_are_preserved() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"retries": 3},
            environment={"retries": 0},
        )
    )

    assert resolved["retries"] == 0

