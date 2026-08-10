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

![Phase 8 recall at 20k scale](../assets/figures/phase-08-20k-recall.png)

### Recall@10 (1M vectors, 3 seeds)

| Bits/vector | PQ | OPQ | TurboQuant |
|-------------|-----|-----|------------|
| 128 | 0.229 | 0.178 | 0.200 |
| 256 | 0.401 | 0.343 | 0.163 |
| 512 | 0.696 | 0.706 | 0.486 |

![Phase 8 recall at 1M scale](../assets/figures/phase-08-1m-recall.png)

### Quantizer Setup or Training (1M scale)

| Method | Training |
|--------|----------|
| TurboQuant setup | <0.01--0.03 s |
| PQ training | 5.35--9.14 s |
| OPQ training | 76.18--149.33 s |

![Phase 8 search latency at 100k scale](../assets/figures/phase-08-100k-search-latency.png)

### Search Latency

TurboQuant's reference PyTorch compact-code scan is 5--19x slower than the
fastest FAISS native kernel at matched database scales. This is an
implementation property: FAISS uses optimized C++/SIMD kernels, while
TurboQuant uses a correctness-oriented blockwise asymmetric scoring loop
over packed scalar codes.

### Resident Index Footprint

Reported resident index footprints are effectively equal across methods at
matched nominal bit budgets. This metric is index storage, not whole-process
RSS. TurboQuant's packed representation achieves the expected payload at
alignment-compatible dimensions.

![Phase 8 recall versus resident footprint at 1M scale](../assets/figures/phase-08-1m-quality-storage-tradeoff.png)

## Interpretation

At 256 and 512 bits/vector, data-dependent PQ/OPQ achieve higher retrieval
recall than the current data-oblivious TurboQuant-inspired implementation at matched
nominal bit budgets across all database scales. At 128 bits/vector, the
ranking is less clear: PQ leads Recall@10, but TurboQuant leads Recall@1 at
1M scale (a result with wide confidence intervals due to 200-query sample).

TurboQuant's quantizer setup is data-oblivious and effectively instantaneous;
building the searchable index still scans and encodes the database. PQ and OPQ
require k-means training over sampled vectors before index construction.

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
`results/turboquant_inspired/phase_08_faiss_rate_matched/`.
