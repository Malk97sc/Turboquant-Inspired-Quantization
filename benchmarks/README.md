# Benchmarks

Retrieval benchmarks live in `experiments/10_faiss_evaluation.py` so they remain importable and
testable. This directory documents benchmark policy rather than duplicating executable code.

- Compare methods only at identical nominal code rates.
- Separate code payload from model and resident-index memory.
- Include training, construction, and query preprocessing in the corresponding timings.
- Repeat across seeds and report uncertainty.
- Preserve raw observations; never hand-edit generated JSON or figures.
- Identify synthetic workloads and do not generalize them to real embeddings.

See `docs/phases/phase_08_summary.md` for the full protocol.
