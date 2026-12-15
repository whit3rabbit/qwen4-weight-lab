# SwiftCut · Qwen4 Weight Lab

## Models and LoRA adapters

| Format | Hugging Face repository | Status |
|---|---|---|
| Standalone · BF16 with FP16 edits | [SwiftCut-Qwen4-35B-A3B](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B) | Build available in Colab |
| GGUF · Q3_K_XL with FP16 attention | [SwiftCut-Qwen4-35B-A3B-GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-GGUF) | Build available in Colab |
| MLX · 4-bit | [SwiftCut-Qwen4-35B-A3B-MLX-4bit](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-MLX-4bit) | Experimental build in Colab |
| LoRA · FP32 | [SwiftCut-Qwen4-35B-A3B-LoRA](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-LoRA) | Planned |
| LoRA · FP16 | [SwiftCut-Qwen4-35B-A3B-LoRA-FP16](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-LoRA-FP16) | Planned |

These are the intended release links. Public downloads are unconfirmed. Private repositories require access.

[Build the models in Colab](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/05_build_adaptive1.ipynb) · [Build instructions](REPRODUCE.md#build-swiftcut) · [Qwen4 base model](https://huggingface.co/Qwen/Qwen4-35B-A3B)

## What SwiftCut changes

**SwiftCut is not a pruned model.** The “cut” applies to the weight delta, the difference between Swift-Qwen4 and Qwen4. We keep 107 directions from that difference and apply them to 71 attention matrices. The edit preserves Qwen4’s architecture and parameter count. The 3.03 MiB figure measures the FP32 factors alone. The experiment logs call this edit `first_2`.

On **48 held-out math problems**, SwiftCut used **18.53% fewer tokens** than base (22,717 vs 27,884). Both scored 48/48. The primary edit, `adaptive1`, scored 47/48 and saved 13.34% including one capped answer. [Holdout results and evidence](docs/04-holdout.md)

**Math only.** These results cover a fixed Q3 backbone. We have no measurements for coding, planning, writing or other non-math tasks.

| Holdout | Generated tokens, base → SwiftCut | Total saved | Thinking segment saved |
|---|---:|---:|---:|
| GSM8K (24) | 5,320 → 4,752 | 10.68% | 21.00% |
| MATH-500 (24 selected) | 22,564 → 17,965 | 20.38% | 27.04% |
| Combined (48) | 27,884 → 22,717 | 18.53% | 26.07% |

The thinking segment counts generated tokens before the closing `</think>` marker. It accounted for 4,290 of the 5,167 tokens saved. [Segment breakdown](docs/04-holdout.md#where-the-tokens-were-saved)

On 24 discovery problems, **SwiftCut generated 25.73% fewer tokens** than the Qwen4-35B-A3B base (9,753 vs 13,132). Both answered all 24 correctly. We tested 58 variants on these same questions using a fixed Q3 backbone. SwiftCut had the lowest token total. It used fewer tokens than all ten [matched controls](docs/04-discovery.md#matched-controls-and-higher-strengths).

[Research paper · HTML](docs/index.html) · [Edit or preview](paper/README.md) · [Reproduce the experiment](REPRODUCE.md) · [Evidence index](evidence/README.md) · [Current status](STATUS.md) · [Guide for coding agents](AGENTS.md)

## Stage 4 discovery results

| Edit | Tokens | Saved vs base | Thinking tokens saved |
|---|---:|---:|---:|
| Base | 13,132 | — | — |
| `adaptive1` · original candidate | 11,224 | 14.53% | 18.78% |
| `first_2` · α = 1 | 9,753 | 25.73% | 35.29% |
| `first_2` · α = 1.5 | 9,859 | 24.92% | 34.00% |
| `first_2` · α = 1 with BF16 rounding | 11,154 | 15.06% | 23.20% |

All five rows scored 24/24. The advantage of `first_2` over `adaptive1` came from MATH-500. One problem reversed the ranking of the two leading strengths. Increasing α after BF16 rounding failed to recover the savings. The rounding test kept the Q3 backbone, so full BF16 performance remains unknown.

[Paired results](docs/04-discovery.md#direction-sweep) · [Rounding and strength](docs/04-discovery.md#strength-and-rounding-with-two-directions) · [E10 baseline](evidence/README.md#e10) · [E18 directions](evidence/README.md#e18) · [E21 follow-up](evidence/README.md#e21)

## Follow the experiment

| Stage | Question | Observation |
|---|---|---|
| [01 · Compare checkpoints](docs/01-comparison.md) | Where did weights change? | All 130 nonzero differences in the scan were attention projections. |
| [02 · Extract directions](docs/02-factorization.md) | Can we keep the patch small? | Adaptive1 stores 119 directions across 71 matrices in 3.39 MiB. |
| [03 · Control the comparison](docs/03-controls.md) | Do the weight changes affect generation? | The published Q3 advantage disappeared on matched successes. A fixed-backbone test gave a different result. |
| [04 · Test strength and controls](docs/04-discovery.md) | Does the change transfer to fresh math problems? | Adaptive1 saved tokens on both suites. One of five matched random edits saved more overall. [Controls](evidence/README.md#e12) · [Adaptive1 strength chart](docs/strength.svg) |

## Verify the results without a GPU

```bash
git clone https://github.com/whit3rabbit/qwen4-weight-lab.git
cd qwen4-weight-lab
python tools/verify.py
```

Python 3.10+ is sufficient. The verifier recomputes the allocation, numeric grades and paired comparisons across 1,884 recorded generations. To run inference, follow the [six Colab notebooks](REPRODUCE.md#rerun-the-models). The shortest path to Stage 4 is 02 → 03a → 04.

Stage 5 v0.2 writes 71 edited projections in FP16. The mixed checkpoint, GGUF and MLX exports need separate evaluation.

## How Swift and this lab change Qwen4

**Swift learns through post-training.** [UkisAI](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B#training-approach) uses on-policy distillation to train on Qwen4’s own generations. It penalizes token choices associated with overthinking without directly rewarding shorter answers.

**We edit weights directly.** We subtract the original Qwen4 weights from Swift’s published weights. For [adaptive1](docs/02-factorization.md), we use singular value decomposition (SVD) to select 119 directions from that difference and add them back to 71 original attention matrices. For SwiftCut, we cap each matrix at two directions, keeping 107 in 3.03 MiB. In Stage 4 we write the edited weights in FP16, keep the Q3 experts fixed, and run no further training.

Quantization and text-only conversion are separate export choices. Token savings measure shorter responses, not a reduction in model parameters.

## Connection to weight-space programming

[Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) by Rikiya Takehi and colleagues inspired this project. Their experiments explore whether an LLM such as Astra can read and write neural network weights directly.

SwiftCut shares the idea of changing behavior by editing weights. We didn’t use Astra to design or apply the edits. We used SVD to extract a compact update from the differences Swift learned during post-training, then tested how much of its effect on math response length carried over to Qwen4.

## Sources and reuse

[Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) · [Unsloth GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) · [Swift GGUF](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GGUF) · [llama.cpp](https://github.com/ggml-org/llama.cpp) · [GSM8K](https://huggingface.co/datasets/openai/gsm8k) · [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500)

Model and dataset terms remain with their publishers. No checkpoint files, generated reasoning traces or personal credentials are included. This repository has no project license selected yet.
