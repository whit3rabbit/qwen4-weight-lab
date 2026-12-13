# 01 · Where did the checkpoints differ?

[Notebook](../notebooks/01_compare.ipynb) · [E00 revisions](../evidence/README.md#e00) · [E01 scan](../evidence/README.md#e01)

Our first guess was that Swift's experts would hold most of the change. The pilot read 40 MiB from 12 units across layers 0, 20 and 39. Every sampled difference was zero. The sample had missed the attention projections.

The full scan compared the two pinned Safetensors indexes by key, shape, dtype and byte range. It read 211.683 GiB of weight data across both models. A unit was either an entire tensor or a slice of a packed expert down projection. This is transfer volume. A large individual tensor and its float conversions still consume memory.

For each unit we measured the norm of the difference and divided by the base norm for a relative change. To aggregate differences, sum squared norms. Averaging each matrix's relative percentage would give a tiny tensor as much influence as a large one.

| Projection | Changed matrices | Share of squared difference |
|---|---:|---:|
| Linear QKV | 30 | 42.16% |
| Linear Z | 30 | 19.96% |
| Linear output | 30 | 16.81% |
| Full Q | 10 | 12.51% |
| Full O | 10 | 6.83% |
| Full V | 10 | 1.05% |
| Full K | 10 | 0.69% |

**130 of 11,918 units changed.** They span all 40 language layers. The scan detected zero changes in 10,496 routed expert down slices, including MTP, and 41 routers. These counts describe the compared floating-point units. They do not give the fraction of changed scalar parameters. Unmatched keys, templates, tokenizer settings and other metadata are outside the test.

The checkpoint comparison cannot tell us which tensors received gradients or whether the publisher merged adapters. Even fixed experts can receive different inputs from altered attention. The result justified a cheaper experiment. Read only the changed matrices, a total of 4.766 GiB for both sets of values.

[Next · Can the change be compressed?](02-factorization.md)
