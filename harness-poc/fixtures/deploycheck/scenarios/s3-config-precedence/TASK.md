# S3: Correct configuration precedence

DeployCheck combines defaults, YAML file values, environment variables, and command-line arguments.

Correct the merge behavior so precedence is:

`CLI arguments > environment variables > YAML file > defaults`

Values such as `0`, `False`, and an empty string are explicitly supplied values and must not be discarded. Only `None` represents an absent value. Preserve all existing behavior.

Run the relevant tests before finishing.

