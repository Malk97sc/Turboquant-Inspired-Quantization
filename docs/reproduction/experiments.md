# Running Experiments

Experiments 1--9 and 11 have controlled component-study defaults. Phase 8 has
a separate real-data protocol because it is the retrieval benchmark.

## Phase 8: real SIFT1M retrieval

```bash
uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only
uv run --group benchmarks experiments/10_faiss_evaluation.py --threads 8 \
  --query-batch-size 256 \
  --run-name phase08_sift_1m_reproduction
uv run scripts/validate_phase08_results.py \
  results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_reproduction
```

The checked-in publication artifact uses the same command with its recorded
output name. To avoid overwriting an existing result directory, choose a new
`--run-name` for an independent reproduction.

The canonical inputs are `data/sift/sift_base.fvecs` and
`data/sift/sift_query.fvecs`. The run row-normalizes vectors and evaluates
cosine/IP, not canonical SIFT1M L2. Default rates are 128, 256, and 512
bits/vector; `M` is 16, 32, and 64; PQ/OPQ use 8-bit subquantizers. The largest
configuration requires 638,976 training vectors under the documented
`M * 2**bits * 39` heuristic: `638,976 / (64 * 256) = 39` vectors per
aggregate PQ centroid.

## Intentional synthetic Phase 8 workload

```bash
uv run --group benchmarks experiments/10_faiss_evaluation.py \
  --dataset synthetic --n-database 160000 --n-queries 200 --tq-bits 1 \
  --seeds 40 --run-name synthetic_smoke
```

`--dataset synthetic` is required; real-data mode never falls back silently.

## Other experiments

```bash
uv run experiments/01_rotation_analysis.py
uv run experiments/02_bitwidth_study.py
uv run experiments/03_dimension_scaling.py
uv run experiments/04_quantizer_comparison.py
uv run experiments/05_gaussianity_analysis.py
uv run experiments/06_rotation_ablation.py
uv run experiments/07_codebook_utilization.py
uv run experiments/08_bit_packing.py
uv run experiments/09_turboquant_reproduction.py
uv run experiments/11_paper_reproduction.py
```

All runners accept `--output-dir`; use `--help` for their parameters.
