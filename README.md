# TurboQuant-Inspired Quantization

[![Documentation](https://img.shields.io/badge/docs-MkDocs-blue)](https://malk97sc.github.io/Turboquant-Inspired-Quantization/)
[![Tests](https://img.shields.io/badge/tests-pytest-success)](https://github.com/Malk97sc/turboquant-inspired-quantization/actions)

TurboQuant-Inspired Quantization is a research and experimental study of
rotation-assisted scalar quantization. It analyzes component behavior,
quantization distortion, ablations, and rate-matched retrieval rather than
claiming TurboQuant superiority or production readiness.

## Scope

Implemented: Haar/random orthogonal rotation, Beta-density scalar quantization,
Gaussian Lloyd-Max quantization, reconstruction, global norm calibration,
packed codes, and a stage-1 compact cosine/inner-product retrieval path.

Not implemented: the TurboQuant paper's 1-bit QJL residual stage, its unbiased
inner-product estimator, the complete paper inner-product pipeline, and a
paper-faithful reproduction of the complete nearest-neighbor method. Retrieval
results in this repository therefore characterize a **stage-1-only,
TurboQuant-inspired codec**.

The repository-specific global scaling extension is called **Norm-Calibrated
TurboQuant**. It is not a paper-defined TurboQuant variant.

![TurboQuant pipeline diagram](docs/assets/diagrams/turboquant-pipeline.svg)

## Research Question

How do rotation, scalar-quantizer design, and norm calibration affect
distortion, physical compression, and matched-rate vector retrieval across the
tested distributions, dimensions, and bitrates?

The experiments show that non-uniform scalar codebooks produce the main
low-rate distortion reduction. In the hardened 1M normalized-SIFT cosine/IP
rerun, PQ has the highest mean Recall@10 at 128 and 256 bits/vector (0.2262 and
0.4077); OPQ leads at 512 bits/vector (0.6980). The stage-1-only TurboQuant
codec reaches 0.1997, 0.1625, and 0.4858 at those rates. These findings do not
establish general ANN performance, production latency, or a comparison with the
paper's full method.

## Retrieval Methodology

Phase 8 uses 128-dimensional SIFT1M base/query vectors, row normalization, and
cosine similarity implemented as inner product. This is not canonical SIFT1M
L2 evaluation. PQ, OPQ, and the scalar codec are rate-matched at 128, 256, and
512 bits/vector. Recall@K is the fraction of exact top-K neighbors recovered.

The benchmark requires `M * 2**bits * 39` training vectors for each PQ/OPQ
configuration, where `M` is the number of PQ subquantizers and 39 is the
repository's stated samples-per-centroid heuristic. The default 1M-vector
protocol uses 638,976 training vectors for the largest `M=64`, 8-bit setting:
`638,976 / (64 * 256) = 39` vectors per aggregate PQ centroid under that
heuristic.

Latency is an implementation-level comparison only: FAISS uses optimized native
PQ/OPQ kernels, while TurboQuant search is a PyTorch reference implementation.
The checked-in run processes its 200-query workload in one 256-query-capacity
batch to avoid repeatedly materializing the same reconstructed code blocks.

## Reproduce

```bash
git clone git@github.com:Malk97sc/Turboquant-Inspired-Quantization.git
cd turboquant-inspired-quantization
```

And after clone the repo:

```bash
uv sync --frozen --group dev --group benchmarks --group docs

uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only

uv run --group benchmarks experiments/10_faiss_evaluation.py --threads 8 \
  --query-batch-size 256 \
  --run-name phase08_sift_1m_reproduction

uv run scripts/validate_phase08_results.py \
  results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_reproduction
```

SIFT1M files are downloaded to `data/sift/` and are never committed. A missing
real dataset fails with acquisition instructions. Synthetic retrieval is
available only when selected explicitly:

```bash
uv run --group benchmarks experiments/10_faiss_evaluation.py \
  --dataset synthetic --n-database 160000 --n-queries 200 --tq-bits 1 \
  --seeds 40 --run-name synthetic_smoke
```

## Quality Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
uv run mkdocs build --strict
```

## Navigate

- [Research objective](docs/research/objective.md)
- [Methodology](docs/methodology/experimental-design.md)
- [Phase 8 retrieval](docs/experiments/phase-08-retrieval.md)
- [Results](docs/results/overview.md)
- [Reproduction guide](docs/reproduction/getting-started.md)
- [Architecture](docs/architecture/overview.md)
- [Limitations and reproduction status](docs/reproduction_status.md)

## License

MIT. See [LICENSE](LICENSE).
