# Retrieval Results

## Authoritative protocol

Phase 8 evaluates normalized SIFT1M vectors at 128 dimensions using cosine
similarity via inner product. It is not canonical SIFT1M L2. The implementation
under test is a **stage-1-only, TurboQuant-inspired codec**; the paper's QJL
residual stage and unbiased inner-product estimator are not present.

PQ, OPQ, and the scalar codec are compared at 128, 256, and 512 bits/vector.
PQ/OPQ use 8-bit subquantizers with `M=16`, `32`, and `64`. The hardened
protocol uses 638,976 SIFT training vectors, satisfying the stated
`M * 2**bits * 39` requirement for the largest configuration.

The hardened artifact is
`results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_hardened_batch256_8threads_20260813/`.
Its `statistics_summary.json`, `raw_results.csv`, figures, and `conclusion.md`
were generated together and validated. It supersedes the earlier 20k, 100k,
and 1M directories, which remain only as historical results from the
superseded training protocol.

## Hardened 1M results

The run uses 1,000,000 base vectors, 200 queries, seeds 40/41/42, and 638,976
training vectors. Values below are mean Recall@10 with 95% confidence intervals.

| Bits/vector | PQ | OPQ | TurboQuant |
| ---: | ---: | ---: | ---: |
| 128 | 0.2262 [0.2215, 0.2309] | 0.1792 [0.1777, 0.1806] | 0.1997 [0.1778, 0.2215] |
| 256 | 0.4077 [0.3971, 0.4182] | 0.3528 [0.3288, 0.3769] | 0.1625 [0.1476, 0.1774] |
| 512 | 0.6863 [0.6805, 0.6922] | 0.6980 [0.6824, 0.7136] | 0.4858 [0.4240, 0.5477] |

PQ leads at 128 and 256 bits/vector. OPQ leads at 512 bits/vector, although
its confidence interval only partially separates from PQ's. The validated
artifact is the source for these values.

## Interpretation boundaries

Recall@K is exact-top-K neighborhood overlap. Reported confidence intervals
vary over documented seeds. Search latency compares FAISS optimized native
PQ/OPQ with a PyTorch reference scan, so it is an implementation-level caveat,
not a general performance conclusion.

See [Phase 8 protocol](../experiments/phase-08-retrieval.md) for data
acquisition, normalization, rate matching, and the explicit synthetic mode.
