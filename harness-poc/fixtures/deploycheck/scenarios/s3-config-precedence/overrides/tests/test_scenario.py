from deploycheck.config import ConfigSources, resolve_config


def test_cli_overrides_environment_and_file() -> None:
    resolved = resolve_config(
        ConfigSources(
            defaults={"timeout_seconds": 100},
            file_values={"timeout_seconds": 200},
            environment={"timeout_seconds": 300},
            cli={"timeout_seconds": 400},
        )
    )

    assert resolved["timeout_seconds"] == 400

