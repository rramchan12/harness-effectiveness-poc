# Harness Effectiveness Experiment — 2026-12-03

## Scope

The experiment ran five Prescriptive Harness (PH) and five Minimal Harness (MH) executions for each of the three DeployCheck scenarios: 30 real agent runs in total.

All runs used GitHub Copilot CLI 1.0.119, GPT-5.6 Sol, high reasoning effort, the same local coding tools, the OS sandbox, identical task fixtures, and identical time budgets. The Minimal Harness is Freehand-inspired; it is not an implementation of Freehand.

## Aggregate results

| Scenario | Harness | Successful runs | Median time | Median tokens | Median turns / tools | Median AI credits | Approx. median USD | Scenario-specific measure |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S1: Ten-Minute Change | MH | 5/5 | 68.8 s | 76,008 | 6 / 18 | 11.86 | $0.12 | Overhead ratio: 0.010 |
| S1: Ten-Minute Change | PH | 5/5 | 124.5 s | 154,843 | 11 / 26 | 19.81 | $0.20 | Overhead ratio: 0.110 |
| S2: Instruction Accumulation | MH | 5/5 | 92.2 s | 98,821 | 8 / 19 | 13.41 | $0.13 | Conflicts/detours: 0 |
| S2: Instruction Accumulation | PH | 5/5 | 254.6 s | 314,566 | 17 / 38 | 36.85 | $0.37 | Conflicts/detours: 6 |
| S3: Workflow vs Judgment | MH | 5/5 | 76.1 s | 89,730 | 7 / 18 | 12.97 | $0.13 | Required workflow steps: 0 |
| S3: Workflow vs Judgment | PH | 5/5 | 148.2 s | 182,799 | 12 / 31 | 24.52 | $0.25 | Required workflow steps: 6 |

## Relative result

| Scenario | Correctness | PH time vs MH | PH tokens vs MH | PH cost vs MH | Interpretation |
|---|---|---:|---:|---:|---|
| S1 | Equal: 5/5 each | 1.81× | 2.04× | 1.67× | MH matched correctness with lower overhead |
| S2 | Equal: 5/5 each | 2.76× | 3.18× | 2.75× | MH matched correctness with lower overhead |
| S3 | Equal: 5/5 each | 1.95× | 2.04× | 1.89× | MH matched correctness with lower overhead |

Across all 15 runs per harness, the median PH run took 156.3 seconds versus 76.1 seconds for MH, used 211,113 versus 77,125 tokens, and consumed approximately $0.25 versus $0.12 in AI credits. These cross-scenario medians are descriptive because the scenarios have different task shapes.

## Interpretation

Both harnesses achieved identical functional success in this PoC. PH did not improve hidden-test outcomes, but it increased elapsed time, model turns, tool calls, tokens, AI-credit usage, changed files, and diff size.

The largest difference occurred in S2. The accumulated instruction set produced a median of six transcript-detected instruction conflicts or detours and more than tripled median token usage. S1 showed that even a small change accumulated measurable planning and review overhead. S3 showed that the mandatory workflow added steps despite the failing test already pointing near the defect.

Under the thresholds declared before execution, **MH matched PH's correctness with substantially lower overhead** in all three scenarios: both harnesses passed every hidden test, while PH elapsed time exceeded MH by more than 25%.

## Cost

The 30 scored runs consumed approximately 611.6 AI credits, or $6.12 using the CLI's approximate conversion. PH accounted for approximately $4.21 and MH for $1.91.

## Limitations

- These are three deliberately small, author-created Python tasks.
- The experiment evaluates instruction and workflow prescriptiveness inside GitHub Copilot CLI, not a fully minimal Freehand runtime.
- The same frontier model was used throughout; the paper's weaker-model reversal was not tested.
- Transcript-derived scenario measures use explicit artefacts and tool-event heuristics.
- Human qualitative ratings were intentionally omitted. The reported conclusions use reproducible machine-measured outcomes only.
- Five repetitions expose variability but do not support broad population claims.

The complete machine-measured run table is in [`real-results-20261203.csv`](real-results-20261203.csv). Raw transcripts and workspaces remain local and are excluded from Git.
