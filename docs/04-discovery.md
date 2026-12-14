# 04 · Does the 3.39 MiB allocation replicate?

[Stage 4 Colab source](../notebooks/04_adaptive1.ipynb) · [E09 plans](../evidence/README.md#e09) · [E10 measurements](../evidence/README.md#e10) · [E12 completed controls](../evidence/README.md#e12)

We froze adaptive1 after the Stage 3 screen and selected fresh discovery questions. Twelve came from GSM8K after excluding the first 40. Twelve came from MATH-500 levels 4 and 5, restricted to plain integer answers without Asymptote diagrams. We deduplicated normalized text and split by deterministic hash before taking questions. The holdout remains separate. These results describe a small, selected subset.

## The primary comparison

| Suite | Base tokens | Adaptive1 | Saved | Thinking saved |
|---|---:|---:|---:|---:|
| GSM8K | 2,417 | 2,049 | 15.23% | 28.29% |
| MATH-500 subset | 10,715 | 9,175 | 14.37% | 17.07% |
| Combined | 13,132 | 11,224 | 14.53% | 18.78% |

Both scored 24/24. Adaptive1 was shorter on 17 questions, longer on five and tied on two. Removing the single most favorable question left 12.57% savings. Thinking fell from 8,055 to 6,542 tokens. Recorded generation time fell from 1,295 to 1,065 seconds on a Tesla T4. This excludes model preparation. No separate runtime adapter or Apple Silicon speedup was measured.

The discovery notebook's stratified paired bootstrap interval for total savings was 6.79% to 20.94%. It resampled matched questions within suite 4,000 times with NumPy seed 42. This interval describes question sampling under this setup. It does not cover new tasks, model families, random seeds or choosing winners across many variants.

## Competing explanations

| Candidate | Correct | All-token saving | Interpretation |
|---|---:|---:|---|
| adaptive1 | 24/24 | 14.53% | Frozen primary candidate |
| selected1 | 24/24 | 16.22% | One direction per selected matrix, 1.98 MiB |
| uniform1 | 23/24 | −9.18% | A capped answer reverses the result |
| exact | 23/24 | −15.42% | One cap, despite 6.02% savings on 23 matched successes |
| random42–46 | 119/120 | −5.86% to 16.40% | Four perfect runs, one uncapped error |
| shuffle42–46 | 119/120 | −10.33% to 14.95% | One capped trial |
| adaptive1_bf16 | 24/24 | 17.10% | Same allocation, rounded through BF16 before FP16 storage |

Selected1 saved 222 more tokens than adaptive1 overall. On MATH-500 source 142 alone it saved 767 more. Random45 beat adaptive1 by 246 tokens overall, yet adaptive1 was shorter on 17 of their 24 paired questions. The five fixed random controls averaged 12,426.6 tokens across the same 24 questions including failures. Adaptive1 used 9.68% fewer than that mean and was shorter on 21 of 24 questions when compared with the per-question seed average. Shuffling ranks among equal-shaped matrices gave a five-seed mean of 12,280.4 tokens. Adaptive1 used 8.60% fewer and was shorter on 17 of 24 questions. The random seeds are perturbation controls on the same prompts. They do not quadruple the sample size.

## The rounding control

Rounding the merged adaptive1 weights through BF16 before FP16 storage produced 10,887 total tokens and 5,727 thinking tokens, down 17.10% and 28.90% from base. This tests offline rounding, not BF16 inference throughput. The recorded randomized control miss was numerical, not a cap or missing format. [E12](../evidence/README.md#e12) · [E13](../evidence/README.md#e13)

| Relative to base | GSM8K (12) | MATH-500 subset (12) | All (24) |
|---|---:|---:|---:|
| adaptive1 | 15.23% | 14.37% | 14.53% |
| adaptive1_bf16 | 8.11% | 19.12% | 17.10% |

Against adaptive1 directly, rounding saved 337 tokens overall but shortened only six answers, lengthened 15 and tied three. MATH-500 source 421 alone saved 369 tokens. Removing that question reverses the ranking. The direct paired bootstrap interval for savings was −9.16% to +11.09%. Keep adaptive1 as the primary candidate. No winner was confirmed on independent data.

## Change the sign, keep the factors

![Measured tokens versus intervention strength](strength.svg)

| Scale | Tokens | Total saved, all 24 | Thinking saved, joint |
|---:|---:|---:|---:|
| −1 | 20,496 | −56.08% | −76.51% |
| −0.5 | 13,326 | −1.48% | 5.31% |
| 0 | 13,132 | 0% | 0% |
| 0.25 | 12,446 | 5.22% | 15.62% |
| 0.5 | 12,472 | 5.03% | 9.42% |
| 0.75 | 11,086 | 15.58% | 21.85% |
| 1 | 11,224 | 14.53% | 18.78% |
| 1.25 | 10,785 | 17.87% | 25.54% |
| 1.5 | 12,124 | 7.68% | 6.21% |
| 1.75 | 13,849 | −5.46% | 17.64% (23 pairs) |
| 2 | 11,499 | 12.44% | 14.07% |

Scale 1.75 solved 23/24 and hit the 4,096-token limit on MATH-500 source 142. Its 15.31% saving on joint successes becomes a 5.46% cost increase when all attempts count. The other scales solved 24/24. On that same problem, scales 1.5 and 2 used 2,644 and 357 tokens respectively. The scale response was not monotonic. [E15 trials](../evidence/README.md#e15) · [E16 audit](../evidence/README.md#e16)

Four MATH-500 problems (498, 142, 421 and 432) added 7,718 tokens under reversal, exceeding the net increase of 7,364. Two problems (142 and 239) account for 873 tokens saved at 1.25 versus 1, exceeding the total 439-token advantage. Against alpha 1, alpha 1.25 was shorter nine times, longer eleven times and tied four times. The direct bootstrap interval spans zero. This supports a follow-up on signed edits. It does not establish a smooth control knob or a best alpha.

## Next experiment

The matched controls and strength sweep are complete. Test direction subsets next. Then compare positive and negative strengths against matched random directions. Choose at most one challenger before opening the reserved questions. See [experiment status](../STATUS.md).

A useful failure criterion is a repeatable increase in caps or accuracy regressions. Retain those rows even if matched-success averages look favorable. A large token count does not by itself identify a reasoning loop.

## Direction sweep

[E09 plans](../evidence/README.md#e09) · [E18 trials](../evidence/README.md#e18) · [E19 grades and paired intervals](../evidence/README.md#e19)

We kept the first min(rank, 2) SVD components of each active matrix. This leaves 35 matrices at rank one and 36 at rank two, or 107 directions in 3.03125 MiB of FP32 factors. The edit removes 12 of adaptive1’s 119 directions. The layer selection stays fixed.

| Discovery subset | Base tokens | Adaptive1 | first_2 | Saved vs base | Saved vs adaptive1 |
|---|---:|---:|---:|---:|---:|
| GSM8K (12) | 2,417 | 2,049 | 2,054 | 15.02% | −0.24% |
| MATH-500 (12) | 10,715 | 9,175 | 7,699 | 28.15% | 16.09% |
| All (24) | 13,132 | 11,224 | 9,753 | 25.73% | 13.11% |

All three answered 24/24 correctly without caps. Against base, first_2 saved 35.29% of thinking tokens and shortened 18 answers, lengthened four and tied two. Total savings had a stratified bootstrap 95% interval of 11.56% to 36.44%. Dropping any one problem left at least 20.32% savings.

Against adaptive1, first_2 shortened eight answers, lengthened four and tied 12. The direct interval was 2.47% to 21.29%. The entire net advantage came from MATH-500. These intervals describe the sample before adjustment for searching 38 variants.

Keeping up to three directions used 11,558 tokens. Keeping only the directions beyond two used 13,219. These outcomes do not show that later directions are harmful in general. Three new variants capped once each. Including failures, after_3, top_8 and remove_64 used 9.53%, 8.35% and 27.58% more tokens than base respectively. Seven of 912 discovery trials reached the cap.

Recheck the direct comparison with `python tools/verify.py --reference adaptive1`.

## Strength and rounding with two directions

[E18 original](../evidence/README.md#e18) · [E21 follow-up](../evidence/README.md#e21) · [E22 paired estimates](../evidence/README.md#e22)

All six edits solved the same 24 discovery problems without caps. Savings use all 13,132 base tokens. The intervals resample questions within suites and do not adjust for variant selection.

| first_2 setting | Tokens | Saved vs base | 95% interval | Thinking saved |
|---|---:|---:|---:|---:|
| α = 0.75 | 11,028 | 16.02% | −0.75% to 30.57% | 22.51% |
| α = 1 | 9,753 | 25.73% | 11.56% to 36.44% | 35.29% |
| α = 1.125 | 11,851 | 9.75% | −2.96% to 22.21% | 12.55% |
| α = 1.25 | 10,780 | 17.91% | 3.37% to 29.01% | 25.69% |
| α = 1.5 | 9,859 | 24.92% | 16.01% to 31.69% | 34.00% |
| α = 1 with BF16 rounding | 11,154 | 15.06% | −1.60% to 24.21% | 23.20% |

Against α = 1, α = 1.5 shortened 13 answers, lengthened seven and tied four. It used 87 fewer tokens on GSM8K and 193 more on MATH-500. Problem 239 alone added 422 tokens. Omitting it flips a 106-token deficit into a 316-token advantage. Retain all problems for the primary comparison.

BF16 rounding added 1,401 tokens versus first_2 at α = 1. The 15.06% saving versus base was below adaptive1_bf16’s 17.10% ([E12](../evidence/README.md#e12)). Both simulate rounding on Q3. A full BF16 export needs its own evaluation.

## Matched controls and higher strengths

[E18 first_2](../evidence/README.md#e18) · [E21 rounding](../evidence/README.md#e21) · [E24 trials and plans](../evidence/README.md#e24) · [E25 grades](../evidence/README.md#e25)

Each row uses the same 24 problems and includes failures. The base spent 13,132 tokens. Negative savings mean higher cost.

| Edit | Correct | Total tokens | Saved vs base |
|---|---:|---:|---:|
| first_2 α = 1 | 24 | 9,753 | 25.73% |
| α = 1.75 | 24 | 13,867 | −5.60% |
| α = 2 | 24 | 11,140 | 15.17% |
| BF16 α = 1 | 24 | 11,154 | 15.06% |
| BF16 α = 1.25 | 24 | 11,468 | 12.67% |
| BF16 α = 1.5 | 23 | 14,154 | −7.78% |
| BF16 α = 1.75 | 24 | 11,884 | 9.50% |

BF16 α = 1.5 saved 12.66% on 23 joint successes but capped on MATH-500 #142. Shuffle 43 saved 15.55% on 23 joint successes but capped on #421, raising its total to 14,036 (6.88% more than base). Each cap cost 4,096 tokens.

Across seeds 42–46, permuting factor coordinates preserved ranks and singular values. These five edits averaged 13,757.8 tokens. Shuffling ranks among equal shapes retained the storage budget while using the destination matrices’ directions. Those five averaged 12,145.2 tokens. The original first_2 used 29.11% and 19.70% fewer tokens respectively than these means. It beat every control on total cost. The shared 24 problems and selection across 58 variants limit generalization. We recommend confirming first_2 at α = 1 on reserved questions.
