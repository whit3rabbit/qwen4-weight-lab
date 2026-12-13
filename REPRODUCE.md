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
- 04 writes `MyDrive/Swift_Qwen4_Stage4_public`. Keep PHASE set to DISCOVERY. To reproduce exactly the recorded **set of variants**, run core and then controls. Then choose custom and set CUSTOM to `alpha_-1,alpha_-0.5,alpha_0.25,alpha_0.5,alpha_0.75,alpha_1.25`. Rerun until remaining is zero. Existing local checkpoints are reused. The full strength preset adds three scales beyond this snapshot. Combine E10 and E12 for comparisons against all 22 completed variants.
- The recorded decoding protocol is greedy with a 4,096-token cap, context 6,144, xhigh requested, and Qwen4 compatibility template. The archive pins models, dataset snapshots, and backend commit. Colab, Python packages, drivers and hardware can change. We do not promise bitwise reproduction or matched timing.

## Metrics

Compute savings as one minus the sum of candidate tokens divided by the sum of reference tokens on the **same** question set. Use all questions to measure aggregate cost, then restrict to mutually correct answers to measure comparable successes. Keep denominators and caps visible. Thinking savings require a measured boundary on both sides. Multiple candidate runs reuse the same questions. Do not treat generations as independent observations.

Stage 4 reports separate GSM8K and MATH-500 results plus their pooled token ratio. Longer problems carry more weight. Discovery confidence intervals use a stratified paired bootstrap over questions, not a guarantee for unseen data. The first stage's numerical scan and the generation experiments answer different questions.
