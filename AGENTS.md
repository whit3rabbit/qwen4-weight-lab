# Working on this lab

Read README.md, STATUS.md, REPRODUCE.md and evidence/README.md before drawing conclusions. Use the evidence ID and exact experiment, suite, comparator and denominator in every new claim. Temperature, alpha, rank, generator speed and tokens per successful answer are different variables.

- Run `python tools/verify.py` before and after changes. It requires only the standard library. Report which tests ran and whether a GPU was used.
- Keep E00–E11 immutable. Add new versioned data and IDs for follow-ups. Preserve failed and capped trials. Publish compact numeric fields, hashes, model revisions and protocols. Exclude secrets, private paths, raw completions, weights and private sharing URLs.
- Pair by experiment, suite and source_index. Distinguish measured outcomes from predicted fit and planned runs. Run names alone do not establish protocol equivalence.
- Preserve the distinction between offline FP16 merges, simulated precision, and runtime adapters. An extracted patch derived from a trained teacher is not independent discovery.
- Do not tune on holdout results. Record plan hashes and score rules before confirmation. Use fresh evaluation questions if changing those choices afterward.
- Keep Colab notebooks output-free. Preserve stage input contracts and never relax layout verification to obtain a result. If the backend changes, record a new run with its own revision.
