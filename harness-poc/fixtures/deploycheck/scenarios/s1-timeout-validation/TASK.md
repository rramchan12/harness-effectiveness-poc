# S1: Validate deployment timeout

DeployCheck accepts `timeout_seconds` values that should be invalid.

Require `timeout_seconds` to be an integer between 1 and 3600, inclusive. Invalid values must raise `ValidationError` with a clear message. Preserve all existing behavior.

Run the relevant tests before finishing.

