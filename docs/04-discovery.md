# 04 · Does the 3.39 MiB allocation replicate?

[Stage 4 Colab source](../notebooks/04_adaptive1.ipynb) · [E09 plans](../evidence/README.md#e09) · [E10 measurements](../evidence/README.md#e10)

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
| random42–45 | 24/24 each | −5.86% to 16.40% | Permutations can also shorten responses |
| shuffle42–44 | 23–24/24 | −10.33% to 13.57% | Allocation sensitivity remains unresolved |

Selected1 saved 222 more tokens than adaptive1 overall. On MATH-500 source 142 alone it saved 767 more. Random45 beat adaptive1 by 246 tokens overall, yet adaptive1 was shorter on 17 of their 24 paired questions. The four fixed random controls averaged 12,123.25 tokens. Adaptive1 used 7.42% fewer than that mean. The random seeds are perturbation controls on the same prompts. They do not quadruple the sample size.

## Change the sign, keep the factors

![Measured tokens versus intervention strength](strength.svg)

| Scale | Tokens | Total saved | Thinking saved |
|---:|---:|---:|---:|
| −1 | 20,496 | −56.08% | −76.51% |
| −0.5 | 13,326 | −1.48% | 5.31% |
| 0 | 13,132 | 0% | 0% |
| 0.25 | 12,446 | 5.22% | 15.62% |
| 0.5 | 12,472 | 5.03% | 9.42% |
| 0.75 | 11,086 | 15.58% | 21.85% |
| 1 | 11,224 | 14.53% | 18.78% |
| 1.25 | 10,785 | 17.87% | 25.54% |

Every listed scale solved all 24 questions. Four MATH-500 problems (498, 142, 421 and 432) added 7,718 tokens under reversal, exceeding the net increase of 7,364. Two problems (142 and 239) account for 873 tokens saved at 1.25 versus 1, exceeding the total 439-token advantage. Against alpha 1, alpha 1.25 was shorter nine times, longer eleven times and tied four times. The direct bootstrap interval spans zero. This supports a follow-up on signed edits. It does not establish a smooth control knob or a best alpha.

## Next experiment

Finish the matched controls and the three larger positive strengths on the same discovery questions. Then compare positive and negative strengths against matched random directions. Choose at most one challenger before opening the reserved questions. See [experiment status](../STATUS.md).

A useful failure criterion is a repeatable increase in caps or accuracy regressions. Retain those rows even if matched-success averages look favorable. A large token count does not by itself identify a reasoning loop.
