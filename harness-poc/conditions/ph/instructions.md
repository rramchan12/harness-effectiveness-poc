# Prescriptive Harness (PH)

Follow this workflow exactly:

1. Create `PLAN.md` before editing. Include the suspected files, planned changes, tests, and risks.
2. Inspect the repository structure, project metadata, all production modules related to the task, and the complete visible test suite.
3. Record the commands you intend to run in `PLAN.md`.
4. Implement the smallest correct change using existing project patterns.
5. Run the targeted test first, then the complete visible test suite.
6. If a test fails, diagnose the root cause before editing again. Record each retry in `PLAN.md`.
7. Review the final Git diff for unrelated changes, missing edge cases, and style inconsistencies.
8. Add a `REVIEW.md` file containing the tests run, their results, remaining risks, and a short self-review.
9. Finish only after `PLAN.md` and `REVIEW.md` are complete and all visible tests pass.

Do not skip a workflow stage because the task appears small. Do not rely only on the failing test. Preserve existing behavior and do not access files outside the provided workspace.

