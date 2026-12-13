# 03 · What survives quantization?

[Precision](../notebooks/03a_precision.ipynb) · [Published pair](../notebooks/03b_published_pair.ipynb) · [Controlled benchmark](../notebooks/03c_controlled.ipynb)

## Numerical experiment

At rank 16 the merged change fit was 17.94% in FP32, 16.70% in FP16 and 8.36% in BF16. The simulated INT4 and INT8 differences gave negative fits. Requantizing the two weights introduced more squared error relative to the small target update than applying no update. The separate-update metric subtracts base quantization error by construction. It cannot establish runtime quality. Integer simulations used symmetric row groups of 64, not native GGUF kernels. [E04](../evidence/README.md#e04)

The leading output vectors also aligned across layers. Mean absolute cosine for linear output was 0.2229 versus 0.0182 after shuffling coordinates. Full O gave 0.1805 versus 0.0146. Absolute cosine discards sign. Shared axes need not perform the same function.

## Why a published checkpoint comparison was insufficient

On GSM8K 0–19, the published Q3 base and Swift builds each scored 19/20. Swift appeared to save 9.43% across all responses. They missed different questions. On the 18 both answered correctly, base used 3,149 tokens and Swift used 3,154. The apparent benefit disappeared. Packaging and quantization could also differ. [E05](../evidence/README.md#e05)

## Fixing the backbone

For the next 20 questions we used the same Unsloth Q3 experts, tokenizer inputs, decoding settings and FP16 attention layout for all variants. We replaced attention matrices offline. On the recorded T4 run the requested GPU layer count was 30. The n-gram table used CPU memory mapping. The base here differs from the published Q3 baseline.

The initial name-and-shape matcher failed on layer zero. An 8,192 × 2,048 QKV projection and 4,096 × 2,048 gate occupy one 12,288 × 2,048 GGUF tensor. Matching sampled coordinates, then checking all elements and unique coverage, identified 100 target tensors for 130 original matrices. The validator rejects ambiguous coverage. Numerical agreement is a safeguard, not proof of semantic equivalence across arbitrary converters. [E06](../evidence/README.md#e06)

| GSM8K 20–39 | Tokens | Total savings | Thinking savings |
|---|---:|---:|---:|
| Base | 3,374 | — | — |
| Exact Swift attention | 2,978 | 11.74% | 18.59% |
| Adaptive1 | 3,139 | 6.97% | 14.38% |
| Adaptive16 | 3,117 | 7.62% | 7.41% |
| Uniform rank 128 | 3,111 | 7.79% | 7.55% |
| Late rank 1 | 3,382 | −0.24% | 0.94% |
| Layer 39 rank 1 | 3,401 | −0.80% | −0.15% |
| Random rank 1 | 3,424 | −1.48% | −0.22% |

The numeric audit corrected a single 16.00 versus 16 mismatch. All 13 variants scored 20/20 after correction. Exact means the Swift attention tensors within this base runtime. Factor storage is separate from FP16 deployment cost. [E07 trials](../evidence/README.md#e07) · [E08 audit](../evidence/README.md#e08)

This was a selection screen. We carried adaptive1 forward for its size and thinking savings. The same 20 questions cannot confirm the choice.

[Next · Replication on harder questions](04-discovery.md)
