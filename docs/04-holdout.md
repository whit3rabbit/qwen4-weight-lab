# Stage 4 · Confirmation on 48 reserved questions

[Trials](../evidence/README.md#e27) · [Numeric grades](../evidence/README.md#e28) · [Frozen selection and paired estimates](../evidence/README.md#e29)

The fixed Q3 experiment compared the primary adaptive1 edit, the discovery finalist first_2 (α = 1, FP16 attention) and the dense exact edit against base. Each received the same 24 GSM8K and 24 integer-answer MATH-500 problems. None of the suite and source-index pairs appear in screening, the published comparison or discovery.

| Edit | Correct | Tokens | All saved | Joint saved (95% interval) | Thinking saved on joint successes |
|---|---:|---:|---:|---:|---:|
| Base | 48/48 | 27,884 | — | — | — |
| adaptive1 | 47/48 | 24,164 | 13.34% | 18.61% (10.12–26.19%) | 25.04% |
| exact | 48/48 | 23,523 | 15.64% | 15.64% (5.71–26.24%) | 19.99% |
| first_2 | 48/48 | 22,717 | 18.53% | 18.53% (11.02–25.42%) | 26.07% |

Each comparison uses base as reference. Joint savings use only questions both solved. Intervals use 4,000 paired bootstrap samples stratified by suite. The first_2 edit saved 10.68% on GSM8K and 20.38% on MATH-500. It shortened 32 answers, lengthened nine and tied seven. Dropping any one problem left at least 14.75% savings overall.

## Why the direct comparison matters

On MATH-500 #9, adaptive1 reached the 4,096-token cap. Base used 3,226 tokens and first_2 used 2,489. That 1,607-token difference exceeded the overall advantage of 1,447 tokens over adaptive1. On the other 47 questions first_2 used 160 more tokens, a saving of −0.80% (95% interval −3.94% to 1.47%). The evidence supports savings versus base. It leaves the efficiency ranking on shared successes unresolved.

The 25.73% discovery estimate came from selecting among 58 variants. Keep it separate from confirmation. Matching base on 48 math questions does not establish equivalent accuracy across tasks or deployment formats.

## Where the tokens were saved

[E27](../evidence/README.md#e27) records total generated tokens and the position of the first closing `</think>` marker. All 48 pairs have a boundary. The remainder includes the marker and formatting, so it is not a pure answer-length metric.

| Math suite | Thinking, base → first_2 | Remainder, base → first_2 | Total saved |
|---|---:|---:|---:|
| GSM8K | 2,647 → 2,091 | 2,673 → 2,661 | 568 |
| MATH-500 | 13,811 → 10,077 | 8,753 → 7,888 | 4,599 |
| Combined | 16,458 → 12,168 | 11,426 → 10,549 | 5,167 |

The 18.53% reduction applies to output tokens on these math questions. We did not measure transfer to non-math tasks. Neither internal reasoning effort nor end-to-end speed can be inferred from these counts alone.
