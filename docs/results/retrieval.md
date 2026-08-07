# Retrieval Results

## Rate-Matched Benchmark

Normalized SIFT vectors, cosine/inner-product retrieval, 128 dimensions.
Multi-seed statistics with Student-t confidence intervals at three database
scales (20k, 100k, 1M vectors).

### Recall@10 (20k vectors, 5 seeds)

| Bits/vector | PQ | OPQ | TurboQuant |
|-------------|-----|-----|------------|
| 128 | 0.457 | 0.401 | 0.352 |
| 256 | 0.616 | 0.568 | 0.364 |
| 512 | 0.817 | 0.831 | 0.684 |

### Recall@10 (1M vectors, 3 seeds)

| Bits/vector | PQ | OPQ | TurboQuant |
|-------------|-----|-----|------------|
| 128 | 0.229 | 0.178 | 0.200 |
| 256 | 0.401 | 0.343 | 0.163 |
| 512 | 0.696 | 0.706 | 0.486 |

### Training Time (at 1M scale)

| Method | Training |
|--------|----------|
| TurboQuant | < 0.1 s |
| PQ | 3--69 s |
| OPQ | 45--811 s |

### Search Latency

TurboQuant's reference PyTorch compact-code scan is 5--19x slower than the
fastest FAISS native kernel at matched database scales. This is an
implementation property: FAISS uses optimized C++/SIMD kernels, while
TurboQuant uses a correctness-oriented blockwise asymmetric scoring loop
over packed scalar codes.

### Resident Memory

Resident memory footprints are effectively equal across methods at matched
nominal bit budgets. TurboQuant's packed representation achieves the
expected storage without overhead at alignment-compatible dimensions.

## Interpretation

At 256 and 512 bits/vector, data-dependent PQ/OPQ achieve higher retrieval
recall than the current data-oblivious TurboQuant implementation at matched
nominal bit budgets across all database scales. At 128 bits/vector, the
ranking is less clear: PQ leads Recall@10, but TurboQuant leads Recall@1 at
1M scale (a result with wide confidence intervals due to 200-query sample).

TurboQuant's training is effectively instantaneous. Its analytic
construction requires no data scan and no iterative optimization. PQ and
OPQ require k-means clustering over training data (tens of seconds to
minutes).

## Important: This is normalized-SIFT cosine/IP

SIFT1M is canonically an L2 benchmark. These results use row-normalized
vectors and inner-product search. They are normalized-SIFT cosine/IP
results and are not directly comparable with published SIFT1M L2 figures.

## Limitations

- Single dataset (normalized SIFT) under one evaluation protocol (cosine/IP).
  Generalization to other distributions and metrics is not established.
- Compact-code search is a PyTorch reference, not a native-kernel optimization.
- RaBitQ is not implemented or compared.
- PQ training set size (12k--100k) may be insufficient for optimal k-means
  convergence at higher M values -- see methodology documentation.

Complete results with uncertainty quantification, multi-scale runs, latency
distributions, construction timings, and raw data are archived in
`results/turboquant_minimal/phase_08_faiss_rate_matched/`.
