# Phase 8 -- Retrieval Evaluation

**Question:** How does TurboQuant's compact-code retrieval compare to rate-matched
PQ and OPQ on real vectors?

**Pillar:** 5 -- Retrieval Evaluation

## Method

Compare PQ, OPQ, and TurboQuant at exactly matched nominal bit budgets on
normalized SIFT vectors using inner-product retrieval (cosine/IP). Multi-seed
statistics with separate training, construction, and search timing at three
database scales.

**Configuration:** 128 dimensions, bit budgets 128/256/512 bits/vector
(corresponding to TurboQuant bitwidths 1/2/4). Database sizes: 20k, 100k, 1M
vectors. 3--5 algorithm seeds, Student-t confidence intervals.

## Results (20k vectors, Recall@10)

| Bits/vector | PQ | OPQ | TurboQuant |
|-------------|-----|-----|------------|
| 128 | 0.457 | 0.401 | 0.352 |
| 256 | 0.616 | 0.568 | 0.364 |
| 512 | 0.817 | 0.831 | 0.684 |

## Results (1M vectors, Recall@10)

| Bits/vector | PQ | OPQ | TurboQuant |
|-------------|-----|-----|------------|
| 128 | 0.229 | 0.178 | 0.200 |
| 256 | 0.401 | 0.343 | 0.163 |
| 512 | 0.696 | 0.706 | 0.486 |

## Interpretation

At 256 and 512 bits, data-dependent PQ/OPQ achieve higher recall than the
current data-oblivious TurboQuant implementation across all database scales.
At 128 bits, TurboQuant is closer but still trails at Recall@10 and Recall@100
(though it leads Recall@1 at 1M scale, a result too uncertain at 200 queries
to interpret as a general advantage).

TurboQuant training is negligible (sub-second vs. tens of seconds for PQ/OPQ),
and resident memory is effectively identical at matched rates. However,
TurboQuant's reference PyTorch compact-code scan is 5--19x slower than
optimized FAISS native kernels. Latency is an implementation property, not an
inherent algorithmic limit.

**These are normalized-SIFT cosine/IP results, not canonical SIFT1M L2.**
Direct comparison with published SIFT1M L2 figures is invalid.

## Detailed Reports

- 

Detailed report at `results/turboquant_minimal/phase_08_faiss_rate_matched/phase08_sift_validation_20k_20260804/conclusion.md`
- 

Detailed report at `results/turboquant_minimal/phase_08_faiss_rate_matched/phase08_sift_intermediate_100k_20260804/conclusion.md`
- 

Detailed report at `results/turboquant_minimal/phase_08_faiss_rate_matched/phase08_sift_large_1m_20260804/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_08_faiss_rate_matched/`
