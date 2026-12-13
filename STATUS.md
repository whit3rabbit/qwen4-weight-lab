# Research status

December 13, 2026 · 1,212 total generations. Stage 4 combines [E10](evidence/README.md#e10) with [E12](evidence/README.md#e12) and [E15](evidence/README.md#e15) and [E18](evidence/README.md#e18) for 912 trials on 24 questions. Subsequent Colab jobs can be ahead of it.

| Stage | Recorded evidence | Status |
|---|---|---|
| 01 | Full comparison | 11,918 units |
| 02 | Factorization | 130 matrices |
| 03a | Numerical tests | 1,485 alignment pairs and 90 precision rows |
| 03b | Published Q3 comparison | 40 trials |
| 03c | Same-backbone comparison | 260 trials |
| 04 | Core, controls strengths and directions | 38 of 70 variants, 24 questions each |
| Confirmation | Reserved questions | No holdout results in this snapshot |

**Primary candidate:** adaptive1, alpha 1. Keep it fixed. The leading exploratory challenger is first_2 (E18–E19). The five random and five shuffled controls are complete. BF16 rounding of first_2 remains untested. None establishes a general mechanism.

## Queue

1. Check the live output folder for newer results before scheduling work. The strength grid is complete. Alpha 1.25 had the lowest total cost in the strength grid. Alpha 1.75 capped once. Keep the original reference frozen. The public notebook starts its own output directory. On a fresh clone, prior private trial files will not be skipped.
2. The direction sweep is complete. Test first_2 with BF16 rounding on discovery before changing Stage 05. Budgets, families and depth remain optional. A plan in [E09](evidence/README.md#e09) is only a specification. Count a variant as finished only with unique records for every requested question.
3. Freeze one challenger, the decoding budget and the score definition. Run HOLDOUT once. Report raw totals, caps, exact paired counts, uncertainty and all accuracy changes.
4. Test a separate runtime adapter, then coding and instruction-following benchmarks. No runtime Metal, MLX or GGUF adapter speedup is established by the current offline merges.

## Unresolved

Are the extracted directions more useful than equal-budget random edits? Do they change termination probabilities or just perturb trajectories? How much of the effect survives different quantizations and unseen problems? The data do not establish how Swift was trained or whether a similar edit can be discovered without a teacher.
