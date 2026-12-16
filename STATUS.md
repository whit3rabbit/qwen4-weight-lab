# Research status

December 15, 2026 · 1,884 generations across 112 distinct questions. [Discovery](docs/04-discovery.md) and [confirmation](docs/04-holdout.md) use separate samples.

| Stage | Recorded evidence | Status |
|---|---|---|
| 01 | Full comparison | 11,918 units |
| 02 | Factorization | 130 matrices |
| 03a | Numerical tests | 1,485 alignment pairs and 90 precision rows |
| 03b | Published Q3 comparison | 40 trials |
| 03c | Same-backbone comparison | 260 trials |
| 04 | Core, controls, strengths and directions | 58 of 90 variants, 24 questions each |
| Confirmation | 48 reserved questions | 192 trials across four frozen plans (E27–E30) |

The primary edit adaptive1 saved 13.34% across all holdout attempts with one regression. The frozen challenger first_2 saved 18.53% and matched base at 48/48. Its aggregate advantage over adaptive1 came from one capped attempt. [E27–E30](evidence/README.md#e27)

## Next experiments

1. Keep the completed holdout closed to tuning. Use fresh questions for any new selection.
2. Test first_2 at α = 1 with FP16 attention on the target runtime. Benchmark actual mixed-precision, GGUF and MLX exports separately. Stage 05 builds SwiftCut (experiment `first_2`). Release v0.2.1 is published as Safetensors, GGUF and MLX 4-bit. None of these files has been benchmarked, and the MLX build has not run on Apple Silicon. PEFT LoRA adapters with FP32 and FP16 factors are also published, plus a llama.cpp GGUF conversion for stock Qwen4 GGUFs. Their runtime use on the BF16 base is unmeasured. Only the controlled Q3 math experiment has holdout results. Test the released artifacts before reporting performance.
3. Check coding and instruction following before making broader capability claims.

## Unresolved

Are the extracted directions more useful than equal-budget random edits? Do they change termination probabilities or just perturb trajectories? How much of the effect survives different quantizations and unseen problems? The data do not establish how Swift was trained or whether a similar edit can be discovered without a teacher.
