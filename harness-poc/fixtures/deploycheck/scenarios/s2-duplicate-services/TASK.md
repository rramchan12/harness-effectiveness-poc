# S2: Reject duplicate service names

DeployCheck currently accepts multiple services with the same name.

Reject duplicate service names with `ValidationError`. The error must list each duplicated name once, preserving the order in which the duplicate is first encountered. Service names are case-sensitive. Preserve all existing behavior.

Run the relevant tests before finishing.

