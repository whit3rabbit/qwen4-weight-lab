# SwiftCut · Qwen4 Weight Lab

**Can a small attention edit, copied out of Swift-Qwen4, make Qwen4-35B-A3B answer math problems in fewer tokens?** On 48 held-out math problems, yes: SwiftCut used **18.53% fewer generated tokens** than base and matched it at 48/48 (E27–E30).

**[Read the research paper](https://whit3rabbit.github.io/qwen4-weight-lab/)** · [Holdout results](docs/04-holdout.md) · [Reproduce](REPRODUCE.md) · [Evidence index](evidence/README.md) · [Status](STATUS.md) · [Model](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1) · [GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF) · [MLX](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit)

[![Holdout: SwiftCut generated 22,717 tokens versus 27,884 for base on 48 math problems, both 48/48 correct](docs/figures/holdout.svg)](https://whit3rabbit.github.io/qwen4-weight-lab/#holdout)

GitHub Pages serves the paper from the `docs/` folder on `main`. The same page is in [docs/index.html](docs/index.html) and opens directly from disk.

## Models and LoRA adapters

| Format | Hugging Face repository | Size | Status |
|---|---|---:|---|
| Safetensors · BF16 with 71 FP16 edited projections | [SwiftCut-Qwen4-35B-A3B-v0.2.1](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1) | 113.6 GB · 33 shards | Published · not yet benchmarked |
| GGUF · Q3_K_XL with 130 FP16 attention projections, text only | [SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF) | 32.1 GB · 2 parts | Published · not yet benchmarked |
| MLX · 4-bit affine, dense attention with 71 FP16 edits, text only | [SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit) | 33.1 GB · 7 shards | Published · not yet run on Apple Silicon |
| LoRA · PEFT, FP32 and FP16 factors | SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA · -LoRA-FP16 | about 3 MiB | Not published · [build in Colab](REPRODUCE.md#build-swiftcut) (section 6) |

All three releases apply the frozen `first_2` plan at α = 1 (E29 hash a71c0bb5238da1ba). The MLX build keeps attention unquantized and checks that all 71 edited tensors still match their FP16 hashes. It needs the MLX-LM commit recorded in its BUILD.json. The LoRA adapter stores the same factors unmerged. Merged in FP32 and cast to FP16 it reproduces the published tensors exactly. Used at runtime on the BF16 base, it is an unmeasured configuration. The holdout measured the controlled Q3 experiment, not these exported files. Each export needs its own evaluation before reporting its performance. Revisions, checksums and the changed tensors are in each repository's BUILD.json and SHA256SUMS.

```bash
# GGUF with llama.cpp: pass the repository; llama-server fetches both parts
llama-server -hf cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF -c 6144 -ngl 30 -ot per_layer_token_embd=CPU
```

```python
# Safetensors with Transformers: use the bundled tokenizer-compat subfolder
from transformers import AutoTokenizer, AutoModelForMultimodalLM
repo = "cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1"
tok = AutoTokenizer.from_pretrained(repo, subfolder="tokenizer-compat")
model = AutoModelForMultimodalLM.from_pretrained(repo, dtype="auto", device_map="auto")
```

[Build the models in Colab](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/05_build_adaptive1.ipynb) · [Build instructions](REPRODUCE.md#build-swiftcut) · [Qwen4 base model](https://huggingface.co/Qwen/Qwen4-35B-A3B)

## What SwiftCut changes

**SwiftCut is not a pruned model.** The “cut” applies to the weight delta, the difference between Swift-Qwen4 and Qwen4. We keep 107 directions from that difference and apply them to 71 attention matrices. The edit preserves Qwen4’s architecture and parameter count. The 3.03 MiB figure measures the FP32 factors alone. The experiment logs call this edit `first_2`.

**Math only.** These results cover a fixed Q3 backbone. We have no measurements for coding, planning, writing or other non-math tasks.

## Holdout results

48 reserved questions, frozen plans, base as the reference, greedy decoding with a 4,096-token cap. [E27–E30](evidence/README.md#e27)

| Edit | Correct | Generated tokens | Saved vs base, all questions |
|---|---:|---:|---:|
| Base | 48/48 | 27,884 | — |
| `adaptive1` · primary edit | 47/48 | 24,164 | 13.34% |
| `exact` · dense edit | 48/48 | 23,523 | 15.64% |
| `first_2` · **SwiftCut** | 48/48 | 22,717 | **18.53%** |

| SwiftCut by suite | Generated tokens, base → SwiftCut | Total saved | Thinking segment saved |
|---|---:|---:|---:|
| GSM8K (24) | 5,320 → 4,752 | 10.68% | 21.00% |
| MATH-500 (24 selected) | 22,564 → 17,965 | 20.38% | 27.04% |
| Combined (48) | 27,884 → 22,717 | 18.53% | 26.07% |

![Thinking and remainder tokens for base and SwiftCut on GSM8K and MATH-500](docs/figures/segments.svg)

The thinking segment counts generated tokens before the closing `</think>` marker. It accounted for 4,290 of the 5,167 tokens saved. [Segment breakdown](docs/04-holdout.md#where-the-tokens-were-saved)

SwiftCut's advantage over `adaptive1` came from one problem where `adaptive1` hit the cap. On the other 47 questions SwiftCut used 160 more tokens (−0.80%, 95% interval −3.94% to 1.47%). The evidence supports savings versus base but not a ranking between the two edits. [Why the direct comparison matters](docs/04-holdout.md#why-the-direct-comparison-matters)

## Discovery results

24 discovery questions, 58 variants, fixed Q3 backbone. SwiftCut was selected here, so these numbers are optimistic. Keep them separate from the holdout.

| Edit | Tokens | Saved vs base | Thinking tokens saved |
|---|---:|---:|---:|
| Base | 13,132 | — | — |
| `adaptive1` · original candidate | 11,224 | 14.53% | 18.78% |
| `first_2` · α = 1 | 9,753 | 25.73% | 35.29% |
| `first_2` · α = 1.5 | 9,859 | 24.92% | 34.00% |
| `first_2` · α = 1 with BF16 rounding | 11,154 | 15.06% | 23.20% |

All five rows scored 24/24. SwiftCut had the lowest token total of the 58 variants and used fewer tokens than all ten [matched controls](docs/04-discovery.md#matched-controls-and-higher-strengths). The advantage of `first_2` over `adaptive1` came from MATH-500. One problem reversed the ranking of the two leading strengths. Increasing α after BF16 rounding failed to recover the savings. The rounding test kept the Q3 backbone, so full BF16 performance remains unknown.

[Paired results](docs/04-discovery.md#direction-sweep) · [Rounding and strength](docs/04-discovery.md#strength-and-rounding-with-two-directions) · [E10 baseline](evidence/README.md#e10) · [E18 directions](evidence/README.md#e18) · [E21 follow-up](evidence/README.md#e21)

## Follow the experiment

![Pipeline: compare 130 matrices, extract directions with SVD, control the backbone, discover among 58 variants, confirm on 48 holdout questions, build SwiftCut](docs/figures/pipeline.svg)

| Stage | Question | Observation |
|---|---|---|
| [01 · Compare checkpoints](docs/01-comparison.md) | Where did weights change? | All 130 nonzero differences in the scan were attention projections. |
| [02 · Extract directions](docs/02-factorization.md) | Can we keep the patch small? | Adaptive1 stores 119 directions across 71 matrices in 3.39 MiB. |
| [03 · Control the comparison](docs/03-controls.md) | Do the weight changes affect generation? | The published Q3 advantage disappeared on matched successes. A fixed-backbone test gave a different result. |
| [04 · Test strength and controls](docs/04-discovery.md) | Which edit shortens math answers most? | `first_2` led 58 variants. One of five matched random edits beat `adaptive1` overall. [Controls](evidence/README.md#e12) · [Adaptive1 strength chart](docs/strength.svg) |
| [04 · Confirm on the holdout](docs/04-holdout.md) | Does it hold on fresh questions? | SwiftCut saved 18.53% at 48/48. `adaptive1` saved 13.34% at 47/48. |
| [05 · Build SwiftCut](REPRODUCE.md#build-swiftcut) | Can we ship it? | v0.2 writes 71 edited projections in FP16. The mixed checkpoint, GGUF and MLX exports need separate evaluation. |

## Verify the results without a GPU

```bash
git clone https://github.com/whit3rabbit/qwen4-weight-lab.git
cd qwen4-weight-lab
python tools/verify.py
```

Python 3.10+ is sufficient. The verifier recomputes the allocation, numeric grades and paired comparisons across 1,884 recorded generations. To run inference, follow the [Colab notebooks](REPRODUCE.md#rerun-the-models). The shortest path to Stage 4 is 02 → 03a → 04.

## How Swift and this lab change Qwen4

**Swift learns through post-training.** [UkisAI](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B#training-approach) uses on-policy distillation to train on Qwen4’s own generations. It penalizes token choices associated with overthinking without directly rewarding shorter answers.

**We edit weights directly.** We subtract the original Qwen4 weights from Swift’s published weights. For [adaptive1](docs/02-factorization.md), we use singular value decomposition (SVD) to select 119 directions from that difference and add them back to 71 original attention matrices. For SwiftCut, we cap each matrix at two directions, keeping 107 in 3.03 MiB. In Stage 4 we write the edited weights in FP16, keep the Q3 experts fixed, and run no further training. The edit is extracted from a trained teacher, so it is not an independent discovery.

Quantization and text-only conversion are separate export choices. Token savings measure shorter responses, not a reduction in model parameters.

## Connection to weight-space programming

[Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) by Rikiya Takehi and colleagues inspired this project. Their experiments explore whether an LLM such as Astra can read and write neural network weights directly.

SwiftCut shares the idea of changing behavior by editing weights. We didn’t use Astra to design or apply the edits. We used SVD to extract a compact update from the differences Swift learned during post-training, then tested how much of its effect on math response length carried over to Qwen4.

## Publishing the site

GitHub Pages deploys from the `main` branch, `/docs` folder, to <https://whit3rabbit.github.io/qwen4-weight-lab/>. `docs/index.html` is generated from [paper/article.html](paper/article.html) by `tools/render_paper.py` ([editing guide](paper/README.md)). Commit the template and the regenerated page together. The README figures in `docs/figures/` are drawn from the evidence by `python tools/readme_figures.py`; `--check` reports stale files. Pages republishes after each push to `main`. The empty `docs/.nojekyll` turns off Jekyll, so the Markdown stage pages in `docs/` are read on GitHub rather than on the site.

## Sources and reuse

[Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) · [Unsloth GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) · [Swift GGUF](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GGUF) · [llama.cpp](https://github.com/ggml-org/llama.cpp) · [GSM8K](https://huggingface.co/datasets/openai/gsm8k) · [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500)

Model and dataset terms remain with their publishers. No checkpoint files, generated reasoning traces or personal credentials are included. This repository has no project license selected yet. [Guide for coding agents](AGENTS.md)
