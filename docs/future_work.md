# Future Work

The engineering blockers found in the 2026-07 audit are addressed in the current codebase. The
remaining work depends on new experiments, external data, or specialized performance engineering.

## Corrected uniform-baseline reruns

Rerun the affected Phase 1–5 and Phase 7 experiments with nearest-level uniform assignment. Review
the new `_nearest` artifacts before replacing any historical numerical comparison or conclusion.

## Real-dataset evaluation

Run the rate-matched retrieval benchmark on appropriately licensed image and embedding datasets.
The benchmark accepts `.npy` and `.fvecs` database/query matrices; this repository intentionally
does not download or redistribute third-party data automatically.

## Independent baselines

Implement and validate RaBitQ from its primary specification before adding comparative results.
Avoid a placeholder baseline or numbers transcribed from a paper because neither would constitute
a controlled reproduction.

## Optimized compact search

The implemented asymmetric distance path operates on packed TurboQuant codes and avoids a decoded
FP32 database. Its PyTorch loop is a correctness-oriented reference. A native FAISS distance
computer, vectorized CPU kernel, or accelerator implementation is required for credible production
latency claims.

## Paper-scale reproduction

Use `experiments/11_paper_reproduction.py` to validate implemented scalar-quantization components.
A full reproduction additionally requires the paper’s exact datasets, preprocessing, baselines,
index settings, hardware disclosure, and named figure/table protocols. Until then, generated
reports explicitly use the term “component reproduction.”

## Distribution licensing

Before public distribution, the repository owner must select and add an explicit software license
and confirm citation metadata. Those are ownership decisions and are not inferred by the codebase.
