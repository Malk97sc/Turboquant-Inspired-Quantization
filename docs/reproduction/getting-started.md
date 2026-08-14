# Getting Started

## Install

```bash
git clone https://github.com/Malk97sc/turboquant-inspired-quantization.git
cd turboquant-inspired-quantization
uv sync --frozen --group dev --group benchmarks --group docs
```

## Check the environment

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
uv run mkdocs build --strict
```

The test count depends on whether optional benchmark dependencies are installed;
use the command output rather than a hard-coded count.

## Obtain and verify SIFT1M

```bash
uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only
```

This creates `data/sift/sift_base.fvecs` and `data/sift/sift_query.fvecs`.
They are 1,000,000x128 and 10,000x128 respectively. The fetcher prints SHA-256
checksums; retain them with reproduced results.

## Run Phase 8

```bash
uv run --group benchmarks experiments/10_faiss_evaluation.py --threads 8 \
  --query-batch-size 256 \
  --run-name phase08_sift_1m_reproduction
uv run scripts/validate_phase08_results.py \
  results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_reproduction
```

For an independent rerun, replace the displayed `--run-name` with a new name.

The default is the real SIFT1M workload. If SIFT is absent, the command fails
with the expected path and the acquisition command; it never substitutes
synthetic vectors.

## Intentional synthetic smoke test

```bash
uv run --group benchmarks experiments/10_faiss_evaluation.py \
  --dataset synthetic --n-database 160000 --n-queries 200 --tq-bits 1 \
  --seeds 40 --run-name synthetic_smoke
```

This is a synthetic clustered workload, not a SIFT result.
