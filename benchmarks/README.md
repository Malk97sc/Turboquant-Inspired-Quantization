# Benchmarks

Retrieval benchmarks live in `experiments/10_faiss_evaluation.py` so they remain importable and
testable. This directory documents benchmark policy rather than duplicating executable code.

- Compare methods only at identical nominal code rates.
- Separate code payload from model and resident-index memory.
- Include training, construction, and query preprocessing in the corresponding timings.
- Repeat across seeds and report uncertainty.
- Fix and record FAISS and PyTorch thread counts; warm up before timing.
- Keep training, construction, and search times separate.
- Use deterministic non-prefix sampling and a separate training split when available.
- Persist each completed configuration to JSONL so long runs can resume safely.
- Preserve raw observations; never hand-edit generated JSON or figures.
- Identify synthetic workloads and do not generalize them to real embeddings.

See `docs/experiments/phase-08-retrieval.md` for the benchmark protocol and
`results/turboquant_inspired/phase_08_faiss_rate_matched/` for the authoritative
run conclusions.
