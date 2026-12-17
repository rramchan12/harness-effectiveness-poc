# Harness Effectiveness PoC

## 1. Overview and Overall Goal

A **harness** is the software layer around a model that prepares its context, gives it instructions and tools, executes its actions, and may manage workflow, memory, budgets, and stopping behaviour. The model provides the reasoning; the harness shapes how that reasoning is applied to a task.

This proof of concept compares two harness configurations:

- **Prescriptive Harness (PH):** detailed instructions, required artefacts, and a fixed workflow.
- **Minimal Harness (MH):** a Freehand-inspired configuration containing the task, essential repository facts, safety boundaries, and budget, while leaving strategy and tool use to the model.

The same model and environment are used in both. Only the task-solving scaffolding changes.

The goal is not to prove that less harnessing is always better. It is to observe when scaffolding improves correctness and control, when its fixed cost exceeds the value it adds, and when guidance created for earlier model limitations becomes unnecessary overhead.

The experiment is informed by [Freehand: The Bitter Lesson Comes to Agent Harnesses](https://arxiv.org/abs/2612.02442), but it is a small lived evaluation rather than a reproduction of the paper.

- **Study Findings publishede in the long form on my LinkedIN newsletter** [Systems That can Act](https://lnkd.in/p/dwkPZ4BX)

```mermaid
flowchart LR
    A[DeployCheck scenario fixture] --> B[Fresh isolated run]
    B --> C{Harness condition}
    C -->|PH| D[Instructions and fixed workflow]
    C -->|MH| E[Minimal guidance and model judgment]
    D --> F[Same model and reasoning effort]
    E --> F
    F --> G[Code change and test results]
    G --> H[Telemetry and human ratings]
    H --> I[Scenario comparison]
```

## 2. System Under Test: DeployCheck

[DeployCheck](harness-poc/fixtures/deploycheck/) is the small Python command-line application used as the object under test. It reads deployment configuration, applies defaults and overrides, and validates service definitions.

The healthy reference implementation is stored under `base/`. Independent scenario overlays introduce only the S1, S2, or S3 defect, while hidden acceptance tests remain outside the agent workspace.

```text
harness-poc/fixtures/deploycheck/base/
harness-poc/fixtures/deploycheck/scenarios/
harness-poc/hidden_tests/
```

## 3. Scenarios

### S1: The Ten-Minute Change

DeployCheck already reads YAML deployment configuration and validates required fields, but it accepts any integer for `timeout_seconds`. The agent must restrict the value to the inclusive range 1–3600 and return a clear validation error for invalid input.

The visible code and tests make the relevant validation area easy to find. Hidden tests cover both boundaries, out-of-range values, negative values, non-integer input, and regressions in existing valid configurations. PH requires planning, broad inspection, a full test run, and a review checklist. MH provides the task, essential repository facts, and safety boundaries, then lets the model decide how much process is necessary.

#### Hypothesis

Both harnesses should produce similar correctness. PH is expected to use more elapsed time, setup and supervision time, turns, tool calls, and tokens. The main differentiator should be the **harness overhead ratio**, not solution quality.

### S2: Instruction Accumulation

DeployCheck currently accepts two or more services with the same name. The agent must reject duplicate names while preserving declaration order in the resulting error message. Hidden tests cover two and three duplicates, unique service lists, case sensitivity, stable error ordering, and existing validation behaviour.

MH receives approximately 10–15 lines containing current setup, style, and test commands. PH receives approximately 200–250 lines of realistic historical guidance: useful error-formatting rules, repeated advice, an obsolete test command, a renamed directory, an unnecessary changelog requirement, and conflicting implementation preferences. The legacy guidance is intentionally plausible rather than obviously incorrect.

#### Hypothesis

The accumulated guidance may improve compliance with error-formatting and ordering conventions, but it is expected to increase instruction conflicts, failed commands, detours, turns, and token usage. Correctness may remain similar unless stale instructions actively steer the implementation away from the current codebase.

### S3: Prescribed Workflow versus Model Judgment

DeployCheck combines configuration from command-line arguments, environment variables, YAML files, and defaults. The intended precedence is `CLI arguments > environment variables > YAML file > defaults`, but the current merge order allows a lower-priority source to override an explicit command-line value.

A visible failing test identifies the symptom and points close to the merge function. Hidden tests exercise every pairwise precedence combination, missing values, falsey values such as `0` and empty strings, and unchanged default behaviour. PH must complete `Plan -> Inspect -> Implement -> Test -> Review` and produce the required artefacts. MH may follow the failing test directly, make a focused correction, and select its own verification depth.

#### Hypothesis

Both harnesses should solve the defect, but PH is expected to add non-editing steps, elapsed time, turns, and tokens without a corresponding improvement in correctness. If its broader review catches a neighbouring precedence edge case that MH misses, PH will have demonstrated measurable value.

## 4. Metrics and Methodology

Every scenario uses the same core scorecard so that results remain comparable.

| Category | Metrics | Measurement |
|---|---|---|
| Outcome | Hidden tests passed, overall success, correctness | Automated tests plus a blinded 0–4 correctness rating |
| Efficiency | Wall-clock time, input/output tokens, estimated cost | Captured from the runner and available model telemetry |
| Agent effort | Model turns, tool calls, retries, failed actions | Counted from the run transcript |
| Human effort | Setup, supervision, and review time | Recorded separately with timestamps |
| Change quality | Code quality, scope discipline, verification quality | Blinded 0–4 ratings |
| Waste | Avoidable work, unrelated edits, repeated actions | Transcript review and diff inspection |

Each scenario adds one **scenario-specific measure** to explain why its results differ:

| Scenario | Scenario-specific measure | What it explains |
|---|---|---|
| S1 | Harness overhead ratio | How much of the total task time was spent on setup, supervision, and ceremony |
| S2 | Instruction conflicts and stale-rule detours | Whether accumulated guidance changed the path or introduced avoidable work |
| S3 | Unnecessary prescribed workflow steps | Whether mandatory process added effort without improving the result |

Key derived measures:

```text
total elapsed = agent runtime + setup + supervision + review

harness overhead ratio =
  (setup + supervision + ceremony time) / total elapsed

success-adjusted cost = total run cost / successful-run rate
```

Measurement ownership:

- **Setup time:** captured automatically by the run wrapper, from condition preparation until the agent starts.
- **Supervision time:** recorded by the experiment operator only while approving, nudging, or otherwise intervening.
- **Ceremony time:** derived from timestamped, harness-required activities such as producing a plan, waiting for approval, completing a mandated review, or running required workflow steps.

### Instrumentation

Each run receives a `run_id`. A wrapper captures timestamps, model and harness versions, turns, tool calls, retries, token/cost telemetry, Git changes, test results, and stop reason. Human setup and supervision time are recorded separately.

Each run produces an immutable evidence folder:

```text
results/raw/<run_id>/
  manifest.json
  events.jsonl
  transcript.jsonl
  diff.patch
  visible-tests.txt
  hidden-tests.txt
  human-timing.csv
```

The report generator derives `runs.csv` and scenario summaries from these files.

#### Why human ratings?

Hidden tests establish functional correctness, but they cannot reliably judge whether a change is unnecessarily broad, difficult to maintain, poorly verified, or reached through avoidable work. Human ratings cover only these qualitative dimensions. They are secondary to automated results, stored separately, and performed without the harness label where practical.

### Methodology

```mermaid
flowchart LR
    A[Clean scenario fixture] --> B[Run wrapper]
    B --> C{Harness condition}
    C -->|PH| D[Agent run]
    C -->|MH| D
    D --> E[Transcript and telemetry]
    D --> F[Git diff and test results]
    E --> G[Run evidence]
    F --> G
    G --> H[Automated metrics]
    G --> I[Blinded human rating]
    H --> J[Scenario comparison]
    I --> J
```

1. Run an excluded pilot and freeze the metrics, budgets, and rating rules.
2. Execute each scenario five times per condition, randomising the order.
3. Keep the model, task, machine, budget, permissions, and clean fixture constant.
4. Score automated results first, add blinded qualitative ratings, then compare the two conditions.

### Result Structure

#### When results are calculated

- **During each run:** the wrapper records time, tokens, turns, tools, retries, and workflow events.
- **After each run:** hidden tests, Git changes, and the blinded qualitative rating complete the run record.
- **After each scenario:** results are aggregated once all PH and MH repetitions for that scenario are complete.
- **After all scenarios:** the three scenario summaries are combined into the overall comparison. Pilot runs are excluded.

#### Per-run results

Each execution contributes one row to the results table.

| Scenario | Run ID | Harness | Success | Test result | Total elapsed | Tokens / cost | Turns / tools | Retries | Scenario-specific measure | Qualitative rating |
|---|---|---|---|---|---|---|---|---|---|---|
| S1: Ten-Minute Change |  |  |  |  |  |  |  |  | Harness overhead ratio |  |
| S2: Instruction Accumulation |  |  |  |  |  |  |  |  | Instruction conflicts / detours |  |
| S3: Workflow vs Judgment |  |  |  |  |  |  |  |  | Unnecessary workflow steps |  |

Additional rows are added for every repeated run under both harness conditions.

#### Aggregate results

This table summarises the repeated runs. A **successful run** passes all required hidden acceptance tests. Success is reported as successful runs divided by total runs; time and cost use the median for each condition.

| Scenario | PH successful runs | MH successful runs | PH median time | MH median time | PH median cost | MH median cost | Main finding | Interpretation |
|---|---|---|---|---|---|---|---|---|
| S1: Ten-Minute Change |  |  |  |  |  |  |  |  |
| S2: Instruction Accumulation |  |  |  |  |  |  |  |  |
| S3: Workflow vs Judgment |  |  |  |  |  |  |  |  |
| Overall |  |  |  |  |  |  |  |  |

## 5. Running the PoC

Install the local runner:

```powershell
python -m pip install -e ".[dev]"
```

Validate the machinery with the deterministic mock agent:

```powershell
harness-poc pilot
```

Run a real one-repeat pilot with GitHub Copilot CLI:

```powershell
harness-poc pilot --config harness-poc/config/experiment.copilot.yaml
```

After reviewing the pilot evidence, execute the configured repeated experiment:

```powershell
harness-poc run --config harness-poc/config/experiment.copilot.yaml
```

Raw evidence and generated reports are written under `results/` and are intentionally excluded from Git. Curated result tables are committed under [`reports/`](reports/). Real-agent runs consume Copilot requests and AI credits.

Generate a partially blinded qualitative review packet:

```powershell
harness-poc rating-packet --config harness-poc/config/experiment.copilot.yaml
```

Complete `results/rating-form.csv`, then map the ratings back to runs:

```powershell
harness-poc import-ratings --config harness-poc/config/experiment.copilot.yaml --rater "<name>"
harness-poc report --config harness-poc/config/experiment.copilot.yaml
```

## 6. Current Results

The completed 30-run GPT-5.6 Sol experiment is documented in:

- [Aggregate analysis](reports/real-experiment-20261203.md)
- [Interactive HTML report](https://rramchan12.github.io/harness-effectiveness-poc/)
- [Per-run machine measurements](reports/real-results-20261203.csv)

The published result uses machine-measured outcomes only. The optional qualitative rating workflow remains available for a future independent review.

