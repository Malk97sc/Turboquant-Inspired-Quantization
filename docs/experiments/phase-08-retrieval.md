# Phase 8 -- Rate-Matched Retrieval

## Scope

Phase 8 evaluates the repository's **stage-1-only, TurboQuant-inspired codec**
against FAISS PQ and OPQ. It does not implement the TurboQuant paper's 1-bit
QJL residual stage, unbiased inner-product estimator, or complete
inner-product/nearest-neighbor pipeline. Results here must not be interpreted
as a reproduction of that complete paper method.

## Dataset and metric

- SIFT1M base/query inputs in `data/sift/`
- 128 dimensions; base and query rows are normalized
- cosine similarity evaluated as inner product
- not canonical SIFT1M L2 evaluation
- Recall@K: fraction of exact top-K neighbors recovered

The acquisition and verification path is:

```bash
uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only
uv run --group benchmarks experiments/10_faiss_evaluation.py --threads 8 \
  --query-batch-size 256 \
  --run-name phase08_sift_1m_reproduction
uv run scripts/validate_phase08_results.py \
  results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_reproduction
```

Missing SIFT inputs produce an explicit error. Synthetic vectors run only with
`--dataset synthetic`.

## Rate matching and training protocol

TurboQuant scalar rates of 1, 2, and 4 bits/dimension correspond to 128, 256,
and 512 bits/vector. PQ/OPQ use 8 bits/subquantizer with `M=16`, `32`, and
`64`, respectively. The repository's minimum training heuristic is:

```text
M * 2**bits_per_subquantizer * 39
```

where 39 is the selected samples-per-centroid requirement. Thus the largest
512-bit configuration requires 638,976 training vectors; the default 1M SIFT
run uses that count, or `638,976 / (64 * 256) = 39` vectors per aggregate PQ
centroid. The generated `statistics_summary.json` records the
configuration, requirement, checksums, seeds, and confirmation that the run
meets the threshold.

## Interpretation and latency

The benchmark compares equal nominal code budgets and reports multi-seed
Recall@1/10/100 with Student-t confidence intervals. Its latency numbers compare
FAISS's optimized native PQ/OPQ kernels with the current PyTorch reference
scan. They establish an implementation-level performance difference, not an
intrinsic algorithmic latency claim.

The default 256-query batch processes the default 200-query workload in one
block. It avoids repeating compact-code reconstruction across smaller query
batches; it does not change scores, rankings, rates, or the stored codec.

The hardened result at
`results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_hardened_batch256_8threads_20260813/`
contains the generated summary, CSV, figures, and conclusion and has passed the
artifact validator. Historical runs retain their provenance but use the
superseded training protocol.
