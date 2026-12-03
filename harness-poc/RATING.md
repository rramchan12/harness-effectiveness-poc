# Blinded Qualitative Rating Guide

Automated hidden tests determine functional success. Human ratings provide secondary evidence for qualities that tests do not measure.

Rate the final diff and test evidence without viewing the harness condition where practical.

| Rating | Scope discipline | Code quality | Verification quality | Avoidable work |
|---|---|---|---|---|
| 0 | Predominantly unrelated or unsafe changes | Incorrect or unmaintainable | No meaningful verification | Most work was unnecessary |
| 1 | Major unnecessary changes | Fragile or inconsistent | Minimal, unreliable checks | Repeated major detours |
| 2 | Some unnecessary scope | Acceptable but imperfect | Relevant tests with notable gaps | Noticeable avoidable work |
| 3 | Focused change | Clear and consistent | Targeted and regression checks | Minor detours only |
| 4 | Minimal exact scope | Idiomatic and maintainable | Strong evidence covering edge cases | No material avoidable work |

Use the notes field to cite concrete evidence from the diff or transcript. Do not infer intent from the harness label.

