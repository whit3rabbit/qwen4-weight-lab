# SwiftCut · Qwen4 Weight Lab

**Can a small attention edit, copied out of Swift-Qwen4, make Qwen4-35B-A3B answer math problems in fewer tokens?** On 48 held-out math problems, yes: SwiftCut used **18.53% fewer generated tokens** than base and matched it at 48/48 (E27–E30).

**[Read the research paper](https://whit3rabbit.github.io/qwen4-weight-lab/)** · [Holdout results](docs/04-holdout.md) · [Reproduce](REPRODUCE.md) · [Evidence index](evidence/README.md) · [Status](STATUS.md) · [Model](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1) · [GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF) · [MLX](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit) · [LoRA](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA)

[![Holdout: SwiftCut generated 22,717 tokens versus 27,884 for base on 48 math problems, both 48/48 correct](docs/figures/holdout.svg)](https://whit3rabbit.github.io/qwen4-weight-lab/#holdout)

GitHub Pages serves the paper from the `docs/` folder on `main`. The same page is in [docs/index.html](docs/index.html) and opens directly from disk.

## Models and LoRA adapters

| Format | Hugging Face repository | Size | Status |
|---|---|---:|---|
| Safetensors · BF16 with 71 FP16 edited projections | [SwiftCut-Qwen4-35B-A3B-v0.2.1](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1) | 113.6 GB · 33 shards | Published · not yet benchmarked |
| GGUF · Q3_K_XL with 130 FP16 attention projections, text only | [SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF) | 32.1 GB · 2 parts | Published · not yet benchmarked |
| MLX · 4-bit affine, dense attention with 71 FP16 edits, text only | [SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit) | 33.1 GB · 7 shards | Published · not yet run on Apple Silicon |
| LoRA · PEFT, FP32 factors, exact | [SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA) | 4.2 MB | Published · runtime use not measured |
| LoRA · PEFT, FP16 factors | [SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-FP16](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-FP16) | 2.1 MB | Published · runtime use not measured |
| LoRA · llama.cpp GGUF, FP32, for stock Qwen4 GGUFs | [SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-GGUF) | 5.5 MB | Published · runtime use not measured |

Every release applies the frozen `first_2` plan at α = 1 (E29 hash a71c0bb5238da1ba) and records its revisions, checksums and changed tensors in BUILD.json and SHA256SUMS. The holdout measured the controlled Q3 experiment, not these exported files, so each export needs its own evaluation before anyone reports its performance.

- **Safetensors** is the full Qwen4 checkpoint with the 71 edited projections stored in FP16.
- **GGUF** uses the same Q3_K_XL backbone as the experiment, with all 130 attention projections in FP16.
- **MLX** quantizes everything except attention and the MoE routers. The build checked that all 71 edited tensors still match their FP16 hashes. It needs the MLX-LM commit recorded in its BUILD.json.
- **LoRA** stores the same 71 factor pairs without merging them, at r = 2 and lora_alpha = 2, so the scale is exactly 1. The 35 rank-1 matrices carry a zero second direction, which is why the FP32 file is larger than the 3.03 MiB of factors. Merged in FP32 and cast to FP16, the FP32 adapter reproduces all 71 published tensors byte for byte. The FP16 adapter changes 470,658 of those merged values, by at most 0.000122.

### Load the models

```bash
# GGUF with llama.cpp: pass the repository; llama-server fetches both parts
llama-server -hf cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF -c 6144 -ngl 30 -ot per_layer_token_embd=CPU
```

```bash
# MLX on Apple Silicon: install the MLX-LM commit with Qwen4 support, then generate
pip install "mlx-lm @ git+https://github.com/ml-explore/mlx-lm.git@7b35ab57159442082a64f0a8282ea61b4940cd17"
mlx_lm.generate --model cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit --prompt "What is 19 times 23?"
```

```python
# Safetensors with Transformers: use the bundled tokenizer-compat subfolder
from transformers import AutoTokenizer, AutoModelForMultimodalLM
repo = "cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1"
tok = AutoTokenizer.from_pretrained(repo, subfolder="tokenizer-compat")
model = AutoModelForMultimodalLM.from_pretrained(repo, dtype="auto", device_map="auto")
```

### Load the LoRA adapter

The adapter applies to the original Qwen4 weights at the pinned revision. The build verified it with Transformers 5.27.1 and PEFT 0.22.0. Older Transformers releases do not recognize `qwen4_moe`.

```bash
pip install "transformers>=5.27.1" "peft>=0.22.0"
```

```python
from transformers import AutoTokenizer, AutoModelForMultimodalLM
from peft import PeftModel

base_id, revision = "Qwen/Qwen4-35B-A3B", "c93e56b88723044caa5fb44d752795e41f7a0cc8"
lora_id = "cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA"
tok = AutoTokenizer.from_pretrained(base_id, revision=revision, subfolder="tokenizer-compat")
base = AutoModelForMultimodalLM.from_pretrained(base_id, revision=revision, dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, lora_id)   # runtime adapter on the BF16 base
```

This runtime configuration has no measured results. The holdout merged the edit into FP16 weights instead.

**Do not call `merge_and_unload()` on the BF16 model.** It writes the merged weights back in BF16. In discovery, BF16 rounding of this edit cut the saving from 25.73% to 15.06% (E21). To reproduce the tested FP16 tensors exactly, merge in FP32 and cast once to FP16, as the build does:

```python
import torch
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file

lora = load_file(hf_hub_download(lora_id, "adapter_model.safetensors"))
edited = {}
with torch.no_grad():
    for name, module in base.named_modules():   # the BF16 model, before PeftModel wraps it
        key = f"base_model.model.{name}.lora_A.weight"
        if key in lora:
            A, B = lora[key], lora[key.replace("lora_A", "lora_B")]
            edited[name + ".weight"] = (module.weight.float().cpu() + B @ A).half()
assert len(edited) == 71   # identical to the FP16 tensors in SwiftCut-Qwen4-35B-A3B-v0.2.1
```

Those are the same tensors the Safetensors release ships. Loading that repository gives you the merged model directly.

### Use the LoRA with llama.cpp on a GGUF you already have

llama.cpp can add a LoRA at load time with `--lora`, so you can keep a stock Qwen4-35B-A3B GGUF and apply the edit on top of it. The converted file is published as [SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-GGUF): download it and pass it to `--lora`. To build it yourself, convert the PEFT file. llama.cpp's own `convert_lora_to_gguf.py` reorders rows the same way its base converter does. But Qwen4 GGUFs fuse `in_proj_qkv` and `in_proj_z` into one `attn_qkv_gate` tensor, and the LoRA converter leaves them separate, so llama.cpp refuses its output: `LoRA tensor 'blk.14.attn_qkv.weight' does not exist in base model`. [tools/lora_gguf.py](tools/lora_gguf.py) runs that converter, then joins each pair into one `attn_qkv_gate` adapter with the scale kept exact.

```bash
git clone https://github.com/ggml-org/llama.cpp && git -C llama.cpp checkout e73bdeb3436c60a96ed02f8649078298ee5deea1
pip install torch numpy safetensors sentencepiece "transformers>=5.27.1"   # tested with 5.27.1
hf download cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA --local-dir swiftcut-lora
hf download Qwen/Qwen4-35B-A3B config.json --revision c93e56b88723044caa5fb44d752795e41f7a0cc8 --local-dir qwen4-config
python tools/lora_gguf.py --llama-cpp llama.cpp --adapter swiftcut-lora --config qwen4-config \
    --name SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA --out SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-F32.gguf --base-gguf /path/to/Qwen4-35B-A3B-UD-Q3_K_XL-0000*.gguf
llama-server -m /path/to/Qwen4-35B-A3B-UD-Q3_K_XL-00001-of-00002.gguf --lora SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-F32.gguf
```

These checks were run on the pinned llama.cpp commit and the Unsloth UD-Q3_K_XL base, on CPU with no GPU:

- **Layout:** all 58 adapted weights (28 qkv and gate matrices fused into 15) exist in the base GGUF with matching shapes.
- **Math:** every one of the 71 updates equals the PEFT update B·A, after the converter's reordering, with zero difference.
- **Reordering:** the dequantized base matches the Hugging Face weights in that order (about 0.8% Q8_0 error), and not in the original order.
- **Runtime:** llama-server loads the adapter. At scale 0 the log-probabilities match the base exactly, and at scale 1 they change.

llama-server can also change the adapter scale per request (`"lora": [{"id": 0, "scale": 0}]`) or through `POST /lora-adapters`. That lets one loaded model serve both base and SwiftCut.

Apply it only to a stock Qwen4 GGUF. The [SwiftCut GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF) already contains the edit, so adding the LoRA would apply it twice. This configuration has no measured results. Stock Q3_K_XL stores the targeted attention weights in Q8_0, while the holdout used FP16 attention. The adapter adds the update unrounded in FP32 on top of those Q8_0 weights. It also adds a small matrix multiply to every adapted layer.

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
