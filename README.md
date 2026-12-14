# Qwen4 Weight Lab

**How much of a model's shorter reasoning can we recover from a few attention directions?**

We compared Qwen4-35B-A3B with Swift-Qwen4, extracted weight differences without further training, and tested them on a fixed quantized backbone. The most useful candidate so far, **adaptive1**, stores 119 directions in 3.39 MiB. On 24 fresh discovery problems it generated **14.53% fewer tokens** while both models answered 24/24 correctly. That is a small math experiment. Across five matched random edits, adaptive1 used 9.68% fewer tokens than their mean, though one seed used fewer still. [E09 plans](evidence/README.md#e09) · [E10 trials](evidence/README.md#e10) · [E12 controls](evidence/README.md#e12) · [E15 strengths](evidence/README.md#e15)

[Research paper · HTML](docs/index.html) · [Edit or preview](paper/README.md) · [Reproduce the experiment](REPRODUCE.md) · [Evidence index](evidence/README.md) · [Current status](STATUS.md) · [Guide for coding agents](AGENTS.md)

![Strength sweep, total generated tokens across the same 24 questions](docs/strength.svg)

**Latest discovery.** Keeping at most two directions per active matrix (first_2) saved **25.73%** versus base at 24/24. Its advantage over adaptive1 came from MATH-500. At α = 1.5 the saving was 24.92%. Rounding the original edit through BF16 reduced savings to 15.06%. [Follow-up](docs/04-discovery.md#strength-and-rounding-with-two-directions) [Paired results and evidence](docs/04-discovery.md#direction-sweep)

## Follow the experiment

| Stage | Question | Observation |
|---|---|---|
| [01 · Compare checkpoints](docs/01-comparison.md) | Where did weights change? | All 130 nonzero differences in the scan were attention projections. |
| [02 · Extract directions](docs/02-factorization.md) | Can we keep the patch small? | A rank-1-equivalent budget bought 119 components across 71 matrices. |
| [03 · Control the comparison](docs/03-controls.md) | Do the weight changes affect generation? | The published Q3 advantage disappeared on matched successes. A fixed-backbone test gave a different result. |
| [04 · Test strength and controls](docs/04-discovery.md) | Does the change transfer to fresh math problems? | Adaptive1 saved tokens on both suites. Reversing the edit increased costs on a few long problems. |

## Verify the results without a GPU

```bash
git clone https://github.com/whit3rabbit/qwen4-weight-lab.git
cd qwen4-weight-lab
python tools/verify.py
```

Python 3.10+ is sufficient. The verifier recomputes the allocation, numeric grades and paired comparisons across 1,332 recorded generations. To run inference, follow the [six Colab notebooks](REPRODUCE.md#rerun-the-models). The shortest path to Stage 4 is 02 → 03a → 04.

[Build Adaptive1 in Colab](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/05_build_adaptive1.ipynb) · [Release instructions](REPRODUCE.md#build-adaptive1). The BF16 checkpoint and optional GGUF and MLX exports await independent evaluation.

## How Swift and this lab change Qwen4

**Swift learns through post-training.** [UkisAI](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B#training-approach) uses on-policy distillation to train on Qwen4’s own generations. It penalizes token choices associated with overthinking without directly rewarding shorter answers.

**We edit weights directly.** We subtract the original Qwen4 weights from Swift’s published weights. For [adaptive1](docs/02-factorization.md), we use singular value decomposition (SVD) to select 119 directions from that difference and add them back to 71 original attention matrices. We write the edited weights in FP16, keep the Q3 experts fixed, and run no further training.

The 3.39 MiB figure measures the stored FP32 factors. Deployed size and runtime overhead are separate questions.

This project was inspired by [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/). We use a trained teacher as a source of candidate edits. Independent discovery of a reasoning mechanism, broader accuracy preservation, and runtime acceleration remain open questions.

## Sources and reuse

[Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) · [Unsloth GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) · [Swift GGUF](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GGUF) · [llama.cpp](https://github.com/ggml-org/llama.cpp) · [GSM8K](https://huggingface.co/datasets/openai/gsm8k) · [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500)

Model and dataset terms remain with their publishers. No checkpoint files, generated reasoning traces or personal credentials are included. This repository has no project license selected yet.
