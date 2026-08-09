# Local datasets

This directory is intentionally data-free. Benchmark datasets can be large and may have licenses
that prohibit redistribution.

The current loaders accept:

- `.npy`: a non-empty, two-dimensional numeric NumPy array.
- `.fvecs`: standard FAISS records with one `int32` dimension prefix per float32 vector.

Pass separate database and query files to `experiments/10_faiss_evaluation.py`; `--training-path`
optionally supplies an independent training split. Subsets are selected deterministically from the
whole file instead of taking a prefix. Optional precomputed ground truth must correspond to the
complete selected database/query workload and the same retrieval metric.

Record dataset origin, license, preprocessing, and train/query split alongside any published
result. The retrieval and component-reproduction runners automatically include SHA-256 checksums
for supplied files in their metadata. In particular, the SIFT runner normalizes vectors and uses
cosine/IP rather than canonical SIFT1M L2 search.
