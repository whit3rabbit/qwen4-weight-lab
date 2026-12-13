# Research status

Snapshot through the 432-trial Stage 4 discovery report. [E10](evidence/README.md#e10) is authoritative for what finished in this snapshot. Subsequent Colab jobs can be ahead of it.

| Stage | Recorded evidence | Status |
|---|---|---|
| 01 | Full comparison | 11,918 units |
| 02 | Factorization | 130 matrices |
| 03a | Numerical tests | 1,485 alignment pairs and 90 precision rows |
| 03b | Published Q3 comparison | 40 trials |
| 03c | Same-backbone comparison | 260 trials |
| 04 | Core, controls and strengths | 18 of 70 variants, 24 questions each |
| Confirmation | Reserved questions | No holdout results in this snapshot |

**Primary candidate:** adaptive1, alpha 1. Keep it fixed. Selected1 and alpha 1.25 are challengers. Random45 is a reason to finish the controls before claiming a learned mechanism.

## Queue

1. Check the live output folder for newer results before scheduling work. Missing controls in this snapshot are random46, shuffle45, shuffle46 and adaptive1_bf16. Missing strengths are 1.5, 1.75 and 2. The public notebook starts its own output directory. On a fresh clone, prior private trial files will not be skipped.
2. Continue discovery with directions, budgets, families and depth. A plan in [E09](evidence/README.md#e09) is only a specification. Count a variant as finished only with unique records for every requested question.
3. Freeze one challenger, the decoding budget and the score definition. Run HOLDOUT once. Report raw totals, caps, exact paired counts, uncertainty and all accuracy changes.
4. Test a separate runtime adapter, then coding and instruction-following benchmarks. No runtime Metal, MLX or GGUF adapter speedup is established by the current offline merges.

## Unresolved

Are the extracted directions more useful than equal-budget random edits? Do they change termination probabilities or just perturb trajectories? How much of the effect survives different quantizations and unseen problems? The data do not establish how Swift was trained or whether a similar edit can be discovered without a teacher.
