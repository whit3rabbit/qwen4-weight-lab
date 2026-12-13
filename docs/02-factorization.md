# 02 · How much of the change fits in a small patch?

[Notebook](../notebooks/02_factorize.ipynb) · [E02 fits](../evidence/README.md#e02) · [E03 singular values](../evidence/README.md#e03)

For each changed matrix, subtract base from Swift in FP32 and approximate the difference by randomized singular value decomposition. Keep the largest 128 estimated components. For a chosen rank, the factor B holds the left vectors scaled by singular values and A holds the right vectors as rows. The patch is B times A. Randomized extraction is approximate and can differ between CPU and GPU.

The score below is one minus the sum of squared residual norms divided by the sum of squared original change norms. It describes reconstruction of the difference, not a percentage of intelligence, accuracy or reasoning recovered.

| Rank per matrix | Estimated fit | FP32 factors |
|---:|---:|---:|
| 1 | 8.72% | 3.40 MiB |
| 4 | 13.08% | 13.59 MiB |
| 16 | 17.94% | 54.38 MiB |
| 128 | 32.44% | 435 MiB |
| 128 after BF16 rounding | 16.03% | Same factors before merge |

A small number of directions carried much of the low-rank signal. The leading direction captured 16.81% of the change in layers 30–39 versus 2.54% in layers 0–9. In layer 39's O projection it captured 38.46%. This made a late-layer intervention worth testing. Its poor behavioral result appears in [E07](../evidence/README.md#e07).

## A byte budget rather than a fixed rank

For an m by n matrix, the next FP32 component costs 4(m+n) bytes. Maintain a priority queue of the next component from each matrix, sorted by squared singular value per byte. Buy the highest-scoring affordable component, then offer the next from that matrix. The greedy rule is a heuristic and does not guarantee a global optimum.

At the cost of one direction per matrix, this selects 119 directions across 71 matrices. The rank histogram from zero through four is 59, 35, 26, 8, 2. The selected factors total 3.39258 MiB and account for 9.82% of squared weight change. We call this **adaptive1**. The number denotes a storage budget. **selected1** instead keeps only the first direction on each of those 71 matrices. **uniform1** uses one on all 130.

The [offline verifier](../tools/verify.py) recovers this allocation from the measured spectrum with no GPU or checkpoint. The next experiment asks whether the numerical differences survive deployment.

[Next · Precision and controlled generation](03-controls.md)
