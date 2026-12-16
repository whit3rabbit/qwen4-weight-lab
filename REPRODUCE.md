# Reproduction guide

## Read the evidence in seconds

With Python 3.10 or newer, run from a checkout. No credentials, network, model or pip packages are needed.

```bash
python tools/verify.py
python tools/verify.py --reference adaptive1
```

The first command verifies file digests, scan counts, per-matrix spectral fit, the greedy allocation, score corrections, question pairing, disjoint test sets and Stage 4 plan hashes. It prints measured totals. The second changes only the Stage 4 comparator. The numeric answer audit starts from extracted final fields. Original generations and chain-of-thought text are not distributed.

## Rerun the models

Open the notebooks below from GitHub in Colab. If this repository is private, authorize Colab for private GitHub access or download the notebook and upload it to Colab. Set a read-only Colab Secret named `HF_TOKEN`. Use the same Drive across stages. Review code before mounting Drive. Outputs and raw trials remain in your own Drive. Do not commit your generated runtime directories.

| Step | Colab | Dependencies and cost |
|---|---|---|
| 01 | [Compare](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/01_compare.ipynb) | Optional. Default 40 MiB pilot. Full run requires SCOPE all and LIMIT_GIB 220. The limit controls planned network traffic. |
| 02 | [Extract](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/02_factorize.ipynb) | Start here to use the E01 targets. Keep defaults. About 4.77 GiB plus overhead. |
| 03a | [Precision](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/03a_precision.ipynb) | Requires 02. Keep PRECISION enabled. Adds about 2.38 GiB of original attention to Drive. |
| 03b | [Published models](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/03b_published_pair.ipynb) | Independent optional branch. Two 30.9 GB downloads sequentially. |
| 03c | [Controlled screen](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/03c_controlled.ipynb) | Requires 02 and 03a. Runs 13 variants on GSM8K 20–39. |
| 04 | [Adaptive1](https://colab.research.google.com/github/whit3rabbit/qwen4-weight-lab/blob/main/notebooks/04_adaptive1.ipynb) | Requires 02 and 03a. Can skip the 03b and 03c generations. Begin with core discovery. |

The recorded GPU was a Tesla T4. Select T4 or L4 for generation. Allow 75 GiB of **local** free disk for a full copy and GGUF rewriting, approximately 8 GiB free Drive space for source caches and reports, and adequate host RAM. The first GPU run compiles the pinned llama.cpp revision. GPU memory errors trigger smaller layer limits. Check logs before comparing timing. A disconnected runtime may need another download.

## Contracts between stages

- 02 writes `MyDrive/Swift_Qwen4_Stage2/448ba4cc6ea4`. The defaults create all_r16/manifest.json and 130 files containing the Swift matrix plus FP32 factors. The name all_r16 refers to the additional compact export. The per-matrix files retain 128 components.
- 03a writes `MyDrive/Swift_Qwen4_Stage3/448ba4cc6ea4/base_c93e56b887`. Changing the first-stage order, enabling a pilot extraction or skipping precision breaks later prerequisites.
- 03c and 04 check the local key order, source norms and locally generated checksums. Randomized SVD can yield different bytes and slightly different models. The published allocation and archived spectrum are frozen for Stage 4. New factors are applied in that order. Substituting a different model requires a new scan and protocol.
- 04 writes `MyDrive/Swift_Qwen4_Stage4_public`. Keep PHASE set to DISCOVERY. To reproduce exactly the recorded **set of variants**, run core, controls, strength and directions in turn. Rerun until remaining is zero. Existing local checkpoints are reused. Combine E10, E12, E15, E18, E21 and E24 for comparisons against all 58 completed variants.
- The recorded decoding protocol is greedy with a 4,096-token cap, context 6,144, xhigh requested, and Qwen4 compatibility template. The archive pins models, dataset snapshots, and backend commit. Colab, Python packages, drivers and hardware can change. We do not promise bitwise reproduction or matched timing.

For just the follow-up, choose `SWEEP=custom` and `PHASE=DISCOVERY`. Enter `first_2,first_2_bf16,first_2_alpha_0.75,first_2_alpha_1.125,first_2_alpha_1.25,first_2_alpha_1.5` in CUSTOM. The notebook includes base, adaptive1 and exact automatically. With the original 38 variants cached this adds 120 generations. Run `python tools/verify.py --reference first_2` for the archived comparison.

The directions sweep now includes the 15 [E24 plans](evidence/extended-plans.json). With the previous 43 variants cached, set TRIAL_LIMIT to 360 and run directions to add the extended sweep. Use the same question counts, protocol and output root. The verifier includes both capped attempts in total cost.

## Metrics

Compute savings as one minus the sum of candidate tokens divided by the sum of reference tokens on the **same** question set. Use all questions to measure aggregate cost, then restrict to mutually correct answers to measure comparable successes. Keep denominators and caps visible. Thinking savings require a measured boundary on both sides. Multiple candidate runs reuse the same questions. Do not treat generations as independent observations.

Stage 4 reports separate GSM8K and MATH-500 results plus their pooled token ratio. Longer problems carry more weight. Discovery confidence intervals use a stratified paired bootstrap over questions, not a guarantee for unseen data. The first stage's numerical scan and the generation experiments answer different questions.

## Build SwiftCut

[Stage 05 notebook](notebooks/05_build_adaptive1.ipynb) uses the Stage 02 and 03a files in Drive. Use a high-RAM runtime with at least 125 GiB free local disk for the mixed checkpoint. Add a Colab secret named `HF_TOKEN` with permission to create and write model repositories. Run all cells to build and upload a private mixed-precision candidate under the token owner's account. Set `UPLOAD=False` for local verification only.

SwiftCut v0.2 uses the frozen first_2 plan (α = 1, E29 hash a71c0bb5238da1ba). The historical filename keeps existing links working. BUILD_MIXED stores 71 edited matrices in FP16 and preserves original dtypes elsewhere. Verify loader dtypes before evaluation. Each exported model needs its own benchmark. Enable `BUILD_GGUF` for the mixed Q3 version or `BUILD_MLX` for experimental text-only MLX conversion. Check the resource estimates in the notebook before combining builds. `BUILD_LORA` writes a PEFT adapter of the 71 factor pairs from the Stage 02 and 03a caches without the mixed master. The FP32 adapter must reproduce every frozen FP16 tensor when merged in FP32. `LORA_FP16` adds a rounded copy and reports how many merged values change. Its names and shapes are checked against the Qwen4 class before upload. Each format gets a separate model card and repository. The `RELEASE` field becomes the repository suffix, for example `SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF`. Its default, `v0.2.1`, names the published builds: [Safetensors](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1), [GGUF](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-GGUF), [MLX 4-bit](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-MLX-4bit), [LoRA](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA) and [LoRA FP16](https://huggingface.co/cowWhySo/SwiftCut-Qwen4-35B-A3B-v0.2.1-LoRA-FP16). Their BUILD.json files record the same plan hash. The notebook will not overwrite a public repository, so choose a new RELEASE to rebuild. The LoRA adapters were first published with `task_type` null. The Hub rejects that value, so `adapter_config.json` and its SHA256SUMS line were later changed to `CAUSAL_LM`. The adapter weights did not change.

## Reproduce the completed holdout

[Confirmation results](docs/04-holdout.md) use Stage 04 with PHASE=HOLDOUT, FINALIST=first_2, GSM_COUNT=24, HARD_COUNT=24, TRIAL_LIMIT=192, MAX_NEW=4096 and CTX=6144. SWEEP is ignored. Preserve the confirmation lock. A rerun on these questions is a replication of an observed sample. Future tuning requires a new independent test set.
