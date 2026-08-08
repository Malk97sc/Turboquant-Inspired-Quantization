# TurboQuant

[![Documentation](https://img.shields.io/badge/docs-MkDocs-blue)](https://malk97sc.github.io/TurboQuant/)
[![Tests](https://img.shields.io/badge/tests-99%20passed-success)](...)

*From scratch implementation and empirical study of rotation-assisted scalar
vector quantization, inspired by the TurboQuant paper (ICLR 2026).*

This project implements the TurboQuant pipeline from first principles and
experimentally investigates its mathematical assumptions, quantization behavior,
compression characteristics, and retrieval performance. It is a systematic
empirical study, not a claim of superiority or a full paper reproduction.

## Research Objective

Investigate how TurboQuant's rotation, scalar quantization, and calibration
mechanisms affect distortion, compression, and vector-search performance across
different data distributions, dimensionalities, and bitrates.

## What Is Implemented

| Component | Status |
|-----------|--------|
| Haar-uniform random rotation (QR + sign correction) | Done |
| Uniform scalar quantization (fixed-range, optimized-range) | Done |
| Gaussian Lloyd-Max quantization | Done |
| Spherical-density (TurboQuant) quantization | Done |
| Global norm calibration (TurboQuant+) | Done |
| Bit packing for compact storage | Done |
| Asymmetric inner-product compact search | Done |
| Rate-matched PQ/OPQ baselines (FAISS) | Done |

## Experimental Structure

Five research pillars, 11 controlled experiments:

| Pillar | Experiments |
|--------|-------------|
| **1. Mathematical Foundations** -- Why rotation works | 01, 03, 05 |
| **2. Quantization Study** -- How quantizer choice affects distortion | 02, 04, 09 |
| **3. Component Ablations** -- Which design choices matter | 06, 07, 09, 11 |
| **4. Physical Compression** -- Actual storage after bit packing | 08 |
| **5. Retrieval Evaluation** -- Real-vector search vs PQ/OPQ | 10 |

## Key Findings

- Random rotation produces approximately Gaussian coordinates ($N(0, 1/d)$)
  across diverse input sources, enabling effective scalar quantization.
- Source-matched quantization (Lloyd-Max, spherical-density) provides the
  dominant distortion reduction at low bitrates.
- Rotation is critical for structured/sparse inputs but marginal for
  already-Gaussian sources.
- On the evaluated normalized-SIFT cosine/IP benchmark, data-dependent PQ/OPQ
  achieve higher retrieval recall than the current data-oblivious TurboQuant
  implementation at matched bit budgets.

## Retrieval Benchmark

Normalized SIFT, cosine/IP, 128 dimensions, 20k vectors, 5 seeds:

| Bits/vector | PQ Recall@10 | OPQ Recall@10 | TurboQuant Recall@10 |
|-------------|-------------|--------------|---------------------|
| 128 | 0.457 | 0.401 | 0.352 |
| 256 | 0.616 | 0.568 | 0.364 |
| 512 | 0.817 | 0.831 | 0.684 |

These are **normalized-SIFT cosine/IP** results, not canonical SIFT1M L2.

## Reproducibility

```bash
git clone git@github.com:Malk97sc/TurboQuant.git
cd turboquant
uv sync --frozen --group dev
uv run pytest  # 99 tests
```

Retrieval benchmarks (requires FAISS and local SIFT data):

```bash
uv sync --frozen --group dev --group benchmarks
uv run --group benchmarks experiments/10_faiss_evaluation.py \
  --database-path data/sift_base.fvecs \
  --queries-path data/sift_query.fvecs
```

## Documentation

Read the **[full documentation](https://malk97sc.github.io/TurboQuant/)** or build
locally:

```bash
uv sync --frozen --group dev --group docs
uv run mkdocs serve
```

Key pages:
- [Research questions & scope](docs/research/objective.md)
- [Mathematical theory](docs/theory/overview.md)
- [All experiments](docs/experiments/overview.md)
- [Results & findings](docs/results/overview.md)
- [API reference](docs/api.md)
- [Reproduction guide](docs/reproduction/getting-started.md)

## Repository

```
turboquant/
├── src/
│   ├── common/             # Shared utilities
│   ├── turboquant_minimal/ # Educational codec
│   └── turboquant_paper/   # Paper-oriented codec
├── experiments/            # 11 experiment runners
├── docs/                   # Documentation + phase reports
├── tests/                  # 99 tests (pytest, strict mypy)
├── results/                # Authoritative results
│   └── legacy/             # Historical artifacts (preserved)
├── pyproject.toml
└── mkdocs.yml
```

## Scope

This project **is**: a from-scratch implementation, an empirical validation study,
a component-level reproduction.

This project **is NOT**: novel research, a full paper reproduction, a production
vector database, a claim of TurboQuant superiority.

See [docs/research/scope.md](docs/research/scope.md) for full scope documentation.

## License

MIT -- see [LICENSE](LICENSE).

## References

- [TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate](https://arxiv.org/abs/2504.19874) (ICLR 2026)
- [RaBitQ](https://arxiv.org/abs/2405.12497)
- [FAISS](https://github.com/facebookresearch/faiss)
