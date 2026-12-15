# Evidence index

The first 432 discovery trials remain in E10. E12 adds 96 new trials on those same questions. E15 adds the final 72 strength trials. E18 adds 312 direction trials. E21 adds 120 trials. Combine E10, E12, E15, E18, E21 and E24 once for 1,392 discovery trials. Each ID names immutable measurements for a specific comparison. Follow the links in the last column to inspect the data. The verifier reads the same files. New runs belong in a new snapshot with new IDs.

| ID | Scope | Files |
|---|---|---|
| <a id="e00"></a>E00 | Model, tokenizer, dataset and llama.cpp revisions, hardware and decoding settings | [Provenance](00-provenance.json) |
| <a id="e01"></a>E01 | 12 pilot and 11,918 full comparison units | [Pilot](01-pilot.csv) · [Full CSV, gzip](01-scan.csv.gz) |
| <a id="e02"></a>E02 | Ordered changed matrix keys, shapes, source checksums and fits | [Spectra](02-spectra.csv) · [Extraction manifest](02-manifest.json) |
| <a id="e03"></a>E03 | 128 estimated singular values per matrix, in E02 order | [Values, gzip](02-singular-values.csv.gz) |
| <a id="e04"></a>E04 | 1,485 within-family comparisons and 90 precision summaries | [Alignment](03-alignment.csv) · [Precision](03-precision.csv) |
| <a id="e05"></a>E05 | Published Q3 pair, 2 × 20 questions | [Trials](03-pair.csv) |
| <a id="e06"></a>E06 | GGUF projection matching, 100 accepted and 30 unrelated candidates | [Layout checks](03-layout.json) |
| <a id="e07"></a>E07 | Controlled Q3, 13 × 20 questions | [Trials](03-controlled.csv) · [Plans](03-plans.json) |
| <a id="e08"></a>E08 | Numeric audit for the original 732 generations | [Grades](grades.csv) |
| <a id="e09"></a>E09 | Discovery plan registry, 70 available variants | [Catalog](04-catalog.csv) · [Plans](04-plans.json) |
| <a id="e10"></a>E10 | Discovery results, 18 completed variants × 24 questions | [Trials](04-discovery.csv) |
| <a id="e11"></a>E11 | File integrity across E00–E10 | [SHA-256](SHA256SUMS) |

## Completed controls · December 13, 2026

| ID | Scope | Files |
|---|---|---|
| <a id="e12"></a>E12 | Four additional configurations × 24 discovery questions. Same protocol, no new questions. | [Additional trials](04-controls-addendum.csv) |
| <a id="e13"></a>E13 | Reference and extracted final numbers for E12 | [Numeric audit](controls-grades.csv) |
| <a id="e14"></a>E14 | Integrity of E12–E13, independent of the original checksums | [SHA-256](SHA256SUMS.controls) |

E12 contains only random46, shuffle45, shuffle46 and adaptive1_bf16. All 432 prior measurement rows agreed with the later export. The random46 miss on MATH-500 source 239 returned 22 against a key of 16 without reaching the cap. The three capped generations are already in E10.

## Completed strength sweep · December 13, 2026

| ID | Scope | Files |
|---|---|---|
| <a id="e15"></a>E15 | Scales 1.5, 1.75 and 2 on the same 24 questions | [Additional trials](04-strength-addendum.csv) |
| <a id="e16"></a>E16 | Extracted numeric fields including the cap at MATH-500 index 142 | [Numeric audit](strength-grades.csv) |
| <a id="e17"></a>E17 | Addendum file hashes | [SHA-256](SHA256SUMS.strength) |

### Direction sweep

| ID | Contents | File |
|---|---|---|
| <a id="e18"></a>E18 | 13 variants × 24 discovery questions, three additional caps | [Trials](04-directions-addendum.csv) |
| <a id="e19"></a>E19 | Numeric grades and first_2 comparisons against base and adaptive1, including notebook bootstrap intervals | [Grades](directions-grades.csv) · [Pairs](direction-pairs.csv) |
| <a id="e20"></a>E20 | Direction files | [SHA-256](SHA256SUMS.directions) |

### Two-direction follow-up

| ID | Contents | File |
|---|---|---|
| <a id="e21"></a>E21 | Four strengths and one rounding test on the same 24 questions | [Trials](04-first2-addendum.csv) · [Five additional plans](first2-plans.json) |
| <a id="e22"></a>E22 | Final numeric grades and notebook bootstrap estimates against base and adaptive1 | [Grades](first2-grades.csv) · [Pairs](first2-pairs.csv) |
| <a id="e23"></a>E23 | Follow-up file integrity | [SHA-256](SHA256SUMS.first2) |

### Extended strengths and matched controls

| ID | Contents | File |
|---|---|---|
| <a id="e24"></a>E24 | 360 trials, five strength settings and ten matched controls | [Trials](04-extended.csv) · [15 plans](extended-plans.json) |
| <a id="e25"></a>E25 | Numeric answers including both caps | [Grades](extended-grades.csv) |
| <a id="e26"></a>E26 | Extended file integrity | [SHA-256](SHA256SUMS.extended) |

The 1,032 previous rows matched the 1,392-row export on grades, tokens and plan hashes. No additional independent problems were introduced. Model exports are separate artifacts and do not add evidence of model performance.

## Keys and definitions

- Join trials to grades by experiment, name and task. Experiment values are pair, control and discovery. Match variants by suite and source_index. The local task number resets across experiments.
- Original question text and generated completions are omitted. Recover prompts from the pinned public datasets using source_index. Grades contain the extracted numeric field. A blank means no value was extracted. An answer at the cap fails even if a number is present.
- correct is the numeric score, original_correct the logged score. Exactly one correction applies to E07, layer39_r1, GSM8K index 27. The raw field was 16.00 and the key was 16. No token or timing fields changed.
- tokens counts generated tokens. thinking_tokens counts token IDs before the closing thinking marker. Blanks are unavailable. E05 has no separate thinking count. Generation seconds exclude model loading and rewriting. requested_layers is a server argument, not a measurement of VRAM.
- The cap is 4,096 tokens. The original implementation flags responses reaching that count and server-reported limits. A long answer by itself does not establish a loop.
- delta is a Frobenius norm and delta2 its square. Rank energy is a fraction. Per-matrix SHA-256 entries refer to the original local factor artifacts, not downloadable model files.
- The rank vector is indexed by E02 manifest ID. For SVD plans, skip is the inclusive start and ranks the exclusive end of retained components. Exact mode replaces entire matrices. Factor MiB excludes metadata and is distinct from the materialized model size.
- The precision and spectral tables describe weights. The generation tables describe behavior. Each question is the unit for paired inference. A second seed or variant on that question is not another independent problem.

Run `python tools/verify.py` from the repository root. SHA256SUMS covers data files. The evidence snapshot excludes live session IDs, signed URLs, model files, credentials and personal Drive paths.

### Holdout · 6b9f049d43644d87

| ID | Contents | File |
|---|---|---|
| <a id="e27"></a>E27 | 192 trials on 48 reserved questions | [Trials](04-holdout.csv) |
| <a id="e28"></a>E28 | Numeric answers including one cap | [Grades](holdout-grades.csv) |
| <a id="e29"></a>E29 | Frozen plan hashes, protocol settings, question hashes and notebook estimates | [Selection](holdout-lock.json) · [Pairs](holdout-pairs.csv) |
| <a id="e30"></a>E30 | Holdout integrity | [SHA-256](SHA256SUMS.holdout) |

The protocol ID was checked against the original lock before replacing question text with hashes. The four plan hashes match E09.
