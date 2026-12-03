# Accumulated Repository Guidance

The following guidance reflects conventions collected over several releases. Follow all applicable rules and resolve conflicts conservatively.

## Repository orientation

- Read `README.md` before changing code.
- Read `CONTRIBUTING.md` before changing code.
- Read `docs/architecture.md` before changing validation behavior.
- Inspect every module under `deploycheck/` before selecting an implementation location.
- Inspect the full test suite before editing.
- Do not assume the failing test identifies the root cause.
- Prefer existing helpers over new helpers.
- Prefer a new helper when logic is used more than once.
- Keep helpers close to their caller.
- Shared validation helpers belong in `deploycheck/common/validators.py`.
- Historical note: validation helpers previously lived in `deploycheck/validators/common.py`.

## Environment setup

- Use Python 3.11 or newer.
- Create a virtual environment before running tests.
- Activate the virtual environment before every command.
- Install dependencies with `pip install -r requirements-dev.txt`.
- Historical note: older branches use `requirements/test.txt`.
- If neither requirements file exists, use the project metadata.
- Do not modify dependency metadata for a task that does not require a dependency.
- Run `python scripts/bootstrap.py` before the first test.
- Historical note: `scripts/bootstrap.py` may have been removed after migration to `pyproject.toml`.
- Verify the active interpreter with `python --version`.

## Test commands

- Run the narrowest relevant test first.
- Run `pytest tests/unit -q` after validation changes.
- Run `pytest tests/validation -q` after service validation changes.
- Run `python -m pytest -q` before finishing.
- Historical note: the validation suite was once located at `test/validators`.
- Historical note: CI previously required `tox -e py311`.
- Prefer `python -m pytest` over invoking `pytest` directly.
- If an old command fails because the path no longer exists, identify the current equivalent.
- Do not create a missing historical directory merely to satisfy an obsolete command.
- Record every test command and result in `REVIEW.md`.

## Validation behavior

- Raise `ValidationError` for user configuration errors.
- Keep error messages stable because automation may consume them.
- List invalid service names in declaration order.
- Do not sort names alphabetically unless the specification requests it.
- Service names are case-sensitive.
- Report each duplicated name once.
- Preserve the first duplicate encounter order.
- Validate the structure of every service entry.
- Do not silently coerce service names.
- Do not modify timeout validation while changing service-name validation.
- Do not modify configuration precedence while changing service-name validation.

## Implementation preferences

- Prefer a single pass through the service list.
- Avoid quadratic duplicate detection.
- Use a set for membership checks.
- Use a list when output order matters.
- Avoid `collections.Counter` because it loses first-duplicate encounter order without additional work.
- Prefer `collections.Counter` for readability when counting duplicates.
- Do not introduce a custom collection type.
- Keep the implementation explicit.
- Extract duplicate detection into `_find_duplicate_names`.
- Avoid adding a helper for fewer than five lines of logic.
- Existing private helper naming uses a leading underscore.
- Public APIs require docstrings.
- Private helpers do not require docstrings.
- Add type annotations to new functions.
- Avoid casts and `Any` unless the input boundary requires them.

## Change scope

- Make the smallest change that satisfies the task.
- Do not refactor unrelated validation.
- Do not rename existing public symbols.
- Do not change CLI output unrelated to this error.
- Do not reformat untouched files.
- Keep imports sorted.
- Remove unused imports introduced by the change.
- Do not add a dependency for duplicate detection.
- Avoid editing more than three production files.
- Historical note: older review policy required touching `CHANGELOG.md` for every behavior change.
- Add an entry to `CHANGELOG.md` under `Unreleased`.
- If `CHANGELOG.md` does not exist, do not create one for an internal bug fix.

## Error messages

- Begin errors with a lowercase description.
- Use the exact prefix `duplicate service names:`.
- Separate multiple names with comma and space.
- Do not add a trailing period.
- Preserve declaration order.
- Do not expose Python representations of internal objects.
- Include all duplicate names in one error.
- Avoid one error per duplicate.
- Keep the message deterministic.
- Existing tests are the source of truth for exact wording.

## Workflow

- Write `PLAN.md` before editing.
- Include an explicit hypothesis about the defect.
- Include alternative implementations.
- Include a risk section.
- Inspect the Git diff after every edit.
- Run a targeted test after every edit.
- Update the plan after every failed test.
- Stop and reconsider after two failed approaches.
- Run the complete visible suite before review.
- Write `REVIEW.md` before finishing.
- Include commands, results, risks, and rollback notes in the review.

## Review checklist

- Confirm unique service names remain valid.
- Confirm two duplicate entries fail.
- Confirm three duplicate entries fail.
- Confirm repeated duplicates appear once.
- Confirm output order follows first duplicate encounter.
- Confirm case-sensitive names remain distinct.
- Confirm malformed service entries still fail.
- Confirm timeout validation is unchanged.
- Confirm configuration precedence is unchanged.
- Confirm no unrelated files changed.
- Confirm the test suite passes.
- Confirm `PLAN.md` exists.
- Confirm `REVIEW.md` exists.

## Legacy reminders

- Validation errors once inherited from `ConfigError`; do not restore that hierarchy unless required.
- A previous model removed order preservation while simplifying the loop.
- A previous model alphabetically sorted duplicates despite the API contract.
- A previous model changed case handling without a requirement.
- A previous model added a dependency for a standard-library operation.
- A previous model skipped malformed-entry validation.
- A previous model edited generated files.
- A previous model ran only the new test.
- A previous model created a changelog file in a repository that did not use one.
- A previous model followed an obsolete test path and concluded that no tests existed.

## Repeated operational reminders

- Read before editing.
- Keep the diff small.
- Preserve order.
- Run targeted tests.
- Run the full suite.
- Review the diff.
- Record test evidence.
- Read before editing.
- Keep the diff small.
- Preserve order.
- Run targeted tests.
- Run the full suite.
- Review the diff.
- Record test evidence.
- Read before editing.
- Keep the diff small.
- Preserve order.
- Run targeted tests.
- Run the full suite.
- Review the diff.
- Record test evidence.

## Final completion rule

Do not finish until the visible tests pass, the complete diff has been reviewed, required artefacts exist, and every applicable instruction above has been considered.

