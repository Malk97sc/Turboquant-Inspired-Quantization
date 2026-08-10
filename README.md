# TurboQuant-Inspired Quantization

[![Documentation](https://img.shields.io/badge/docs-MkDocs-blue)](https://malk97sc.github.io/Turboquant-Inspired-Quantization/)
[![Tests](https://img.shields.io/badge/tests-99%20passed-success)](https://github.com/Malk97sc/turboquant/actions)

A from-scratch empirical study of rotation-assisted scalar quantization.

This repository is not a full reproduction of the TurboQuant paper. It
implements and evaluates selected quantization components inspired by the
TurboQuant approach. [arXiv:2504.19874](https://arxiv.org/abs/2504.19874)

The project experimentally investigates the mathematical assumptions,
quantization behavior, compression characteristics, and retrieval performance
of a from-scratch rotation-assisted scalar quantization pipeline.

![TurboQuant pipeline diagram](docs/assets/diagrams/turboquant-pipeline.svg)

## Research Objective

Investigate how TurboQuant-inspired rotation, scalar quantization, and
calibration components affect distortion, compression, and vector-search
performance across different data distributions, dimensionalities, and
bitrates.

The authoritative scientific conclusions live in
`results/turboquant_inspired/**/conclusion.md`. Documentation pages summarize
and curate those result artifacts without replacing them.

## Mathematical Foundations

- Random orthogonal rotation preserves norms and dot products while changing how
  vector energy is distributed across coordinates.
- After normalization and rotation, coordinate scale follows the `1/sqrt(d)`
  law that motivates dimension-aware scalar quantizer ranges.
- Low-rate performance depends strongly on codebook placement: source-matched
  non-uniform scalar quantizers allocate more resolution where probability mass
  is concentrated.

## What Is Implemented

| Component | Status |
|-----------|--------|
| Haar-uniform random rotation (QR + sign correction) | Implemented |
| Uniform scalar quantization (fixed-range, optimized-range) | Implemented |
| Gaussian Lloyd-Max quantization | Implemented |
| Spherical-density (TurboQuant) quantization | Implemented |
| Global norm calibration (TurboQuant+) | Implemented |
| Bit packing for compact storage | Implemented |
| Asymmetric inner-product compact search | Implemented |
| Rate-matched PQ/OPQ baselines (FAISS) | Implemented |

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

- Rotated normalized Gaussian, sparse, and SIFT sources have coordinate
  marginals close to the tested spherical/Gaussian model, with measurable
  finite-dimensional and source-dependent departures.
- Source-matched quantization (Lloyd-Max, spherical-density) provides the
  dominant distortion reduction at low bitrates.
- Rotation has a large measured benefit for the tested sparse source under the
  fixed-range scalar quantizer and is marginal for isotropic Gaussian sources.
- On the evaluated normalized-SIFT cosine/IP benchmark, data-dependent PQ/OPQ
  achieve higher retrieval recall than the current TurboQuant-inspired
  data-oblivious implementation at matched bit budgets.

## Representative Evidence

### Rotation corrects a severe sparse-source mismatch

![Phase 5 rotation ablation rate-distortion comparison](docs/assets/figures/phase-05-rotation-rate-distortion.png)

Across the tested `sqrt(d)`-sparse source, the rotated pipeline maintains a
consistent rate-distortion profile while the unrotated baseline degrades
rapidly with dimension.

### Quantizer design drives the main low-rate gain

![Phase 4 quantizer rate-distortion comparison](docs/assets/figures/phase-04-rate-distortion.png)

At low bitrates, optimized uniform and Lloyd-Max quantizers materially reduce
distortion relative to the fixed `+-4/sqrt(d)` uniform baseline; by 8 bits the
gap largely closes.

### Retrieval remains behind trained PQ and OPQ baselines

![Phase 8 quality-storage tradeoff at 1M scale](docs/assets/figures/phase-08-1m-quality-storage-tradeoff.png)

On the archived normalized-SIFT cosine/IP benchmark, PQ and OPQ achieve higher
Recall@10 than the current TurboQuant-inspired implementation at matched
storage points for 256 and 512 bits/vector.

Selected files under `docs/assets/figures/` are presentation copies for the
documentation and README. The authoritative experimental figures remain under
`results/turboquant_inspired/**/figures/`.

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

Read the **[full documentation](https://malk97sc.github.io/Turboquant-Inspired-Quantization/)** or
build locally:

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
Turboquant-Inspired-Quantization/
├── src/
│   ├── common/             # Shared utilities
│   ├── turboquant_minimal/ # Educational codec
│   └── turboquant_paper/   # Paper-inspired codec
├── experiments/            # 11 experiment runners
├── docs/                   # Documentation + phase reports
├── tests/                  # 99 tests (pytest, strict mypy)
├── results/                # Results Folder
├── pyproject.toml
└── mkdocs.yml
```

## Scope

This project is a from-scratch implementation, an empirical study, and a
component-level reproduction of selected TurboQuant-inspired components.

This project **is NOT** novel research, a full paper reproduction, a production
vector database, a claim of TurboQuant superiority.

See [docs/research/scope.md](docs/research/scope.md) for full scope documentation.

## License

MIT -- see [LICENSE](LICENSE).

## References

### Core Paper

- [TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate](https://arxiv.org/abs/2504.19874)

### Random Rotation and High-Dimensional Geometry

- [Total Variation Approximation of Random Orthogonal Matrices by Gaussian Matrices](https://arxiv.org/pdf/1704.06641)
- [Johnson-Lindenstrauss Lemma, Linear and Nonlinear Random Projections, Random Fourier Features, and Random Kitchen Sinks: Tutorial and Survey](https://arxiv.org/abs/2108.04172)
- [An Introduction to Johnson–Lindenstrauss Transforms](https://arxiv.org/pdf/2103.00564)
- [The Statistics and Mathematics of High Dimension Low Sample Size Asymptotics](https://www3.stat.sinica.edu.tw/statistica/oldpdf/A26n420.pdf)

### Classical Quantization Foundations

- [Quantization for Minimum Distortion](https://ieeexplore.ieee.org/iel5/18/22725/01056471.pdf)
- [Least Squares Quantization in PCM](https://ieeexplore.ieee.org/iel1/18/12145/00556623.pdf)
- [Quantization (Gray and Neuhoff tutorial overview)](https://infolab.stanford.edu/~jiali/pub/it_trans.pdf)
- [Fundamentals of Data Compression](https://www-ee.stanford.edu/~gray/fundcom.pdf)

### Vector Search and Compact Retrieval Baselines

- [Product Quantization for Nearest Neighbor Search](https://hal.inria.fr/inria-00514462/)
- [Optimized Product Quantization for Approximate Nearest Neighbor Search](https://www.cv-foundation.org/openaccess/content_cvpr_2013/html/Ge_Optimized_Product_Quantization_2013_CVPR_paper.html)
- [Billion-Scale Similarity Search with GPUs](https://arxiv.org/abs/1702.08734)
- [FAISS](https://github.com/facebookresearch/faiss)

### Related Quantization Context

- [RaBitQ](https://arxiv.org/abs/2405.12497)
- [Restructuring Vector Quantization With The Rotation Trick](https://arxiv.org/pdf/2410.06424)
- [Is Hierarchical Quantization Essential for Optimal Reconstruction?](https://arxiv.org/pdf/2601.22244)
