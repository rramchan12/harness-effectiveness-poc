# Real Agent Pilot — 2026-12-03

This pilot ran one PH and one MH execution for each scenario using GitHub Copilot CLI 1.0.119, GPT-5.6 Sol, and high reasoning effort.

All six runs passed the visible and hidden tests. The sample size is one run per scenario and harness, so these results validate the experiment and indicate direction; they are not the final result.

## Scenario results

| Scenario | Harness | Success | Elapsed | Tokens | Turns / tools | AI credits | Approx. USD | Scenario-specific measure |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S1: Ten-Minute Change | MH | Pass | 84.3 s | 62,454 | 5 / 17 | 11.18 | $0.11 | Overhead ratio: 0.008 |
| S1: Ten-Minute Change | PH | Pass | 227.3 s | 229,207 | 15 / 34 | 26.30 | $0.26 | Overhead ratio: 0.083 |
| S2: Instruction Accumulation | MH | Pass | 96.2 s | 104,155 | 8 / 20 | 14.75 | $0.15 | Conflicts/detours: 0 |
| S2: Instruction Accumulation | PH | Pass | 425.1 s | 515,377 | 23 / 46 | 52.66 | $0.53 | Conflicts/detours: 5 |
| S3: Workflow vs Judgment | MH | Pass | 85.4 s | 89,730 | 7 / 18 | 12.97 | $0.13 | Required workflow steps: 0 |
| S3: Workflow vs Judgment | PH | Pass | 148.2 s | 182,799 | 12 / 31 | 24.53 | $0.25 | Required workflow steps: 6 |

## Pilot totals

| Harness | Successful runs | Elapsed | Tokens | AI credits | Approx. USD |
|---|---:|---:|---:|---:|---:|
| MH | 3/3 | 266.0 s | 256,339 | 38.90 | $0.39 |
| PH | 3/3 | 800.6 s | 927,383 | 103.49 | $1.03 |

## Initial observation

Correctness was equal in this pilot: both harnesses passed every hidden test. PH used roughly three times the elapsed time, 3.6 times the tokens, and 2.7 times the AI credits in aggregate. The strongest difference appeared in S2, where the accumulated instruction set produced observable conflicts and detours.

Human qualitative ratings have not been added. Additional repetitions are required before drawing scenario-level conclusions.
