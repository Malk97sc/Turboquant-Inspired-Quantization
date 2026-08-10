# TurboQuant-Inspired Quantization Roadmap

## Objective

Build a from-scratch, reproducible implementation of selected
TurboQuant-inspired quantization components and experimentally investigate the
assumptions, design choices, and operating conditions that determine their
quantization and retrieval performance.

## Research Questions

**Primary:** How do TurboQuant's rotation, scalar quantization, and calibration
mechanisms affect distortion, compression, and vector-search performance across
different data distributions, dimensionalities, and bitrates?

**Secondary:** Under what conditions does the data-oblivious TurboQuant approach
provide advantages or disadvantages relative to established data-dependent baselines
such as PQ and OPQ?

---

## Pillar 1 — Mathematical Foundations

**Question:** Why do random rotations make scalar quantization effective in high
dimensions?

| Experiment | Runner | Status |
| --- | --- | --- |
| Rotation Analysis | `01_rotation_analysis.py` | Complete |
| Dimension Scaling | `03_dimension_scaling.py` | Complete |
| Gaussianity Analysis | `05_gaussianity_analysis.py` | Complete |

Key findings:
- For the tested normalized sources, rotated coordinate marginals are close to
  the finite-sphere law and its Gaussian approximation.
- Cosine similarity is approximately dimension-invariant for the normalized-Gaussian
  4-bit sweep; per-coordinate MSE falls as `1/d` because vector norm is fixed.
- Higher dimensions increase mean per-vector codebook coverage. The coordinate
  standard deviation follows `1/sqrt(d)` by normalization, while higher moments
  show finite-dimensional departures from Gaussianity.

## Pillar 2 — Quantization Study

**Question:** How does scalar quantizer choice affect distortion and rate-distortion
behavior?

| Experiment | Runner | Status |
| --- | --- | --- |
| Bitwidth Study | `02_bitwidth_study.py` | Complete |
| Quantizer Comparison | `04_quantizer_comparison.py` | Complete (rerun nearest-level, incl. optimized uniform) |
| TurboQuant Component Study | `09_turboquant_reproduction.py` | Complete |

Key findings:
- Source-matched non-uniform quantization (Lloyd-Max, spherical-density) provides the
  dominant low-rate distortion gain over uniform quantization.
- The optimized-range uniform quantizer is a stronger baseline than the fixed 4-sigma
  version, particularly at low bitrates.
- The measured rate-distortion curve supports choosing a bitrate against an
  application-specific quality or storage target; no universally best bitrate
  is established.

## Pillar 3 — Component Ablations

**Question:** Which TurboQuant design choices actually contribute to performance?

| Experiment | Runner | Status |
| --- | --- | --- |
| Rotation Ablation | `06_rotation_ablation.py` | Complete |
| Codebook Utilization | `07_codebook_utilization.py` | Complete |
| TurboQuant Component Study | `09_turboquant_reproduction.py` | Complete |
| Component Reproduction | `11_paper_reproduction.py` | Complete and reviewed |

Key findings:
- Rotation has a large measured effect for the tested sparse source under the
  fixed-range quantizer and is marginal for the tested isotropic Gaussian source.
- Spherical and Gaussian codebooks are numerically close after rotation, with
  individual Phase 9 differences up to 0.65% in magnitude.
- Global norm calibration has negligible average impact.
- Unique-code occupancy overstates useful codebook usage for unrotated sparse vectors.

## Pillar 4 — Physical Compression

**Question:** How does logical quantization translate to actual compact representations?

| Experiment | Runner | Status |
| --- | --- | --- |
| Bit Packing | `08_bit_packing.py` | Complete |

Key findings:
- 2-bit and 4-bit packing deliver expected storage reductions against uint8 storage.
- 8-bit packing is neutral (same as uint8).
- Padding overhead only appears when dimensions are not aligned with the packing
  boundary.

## Pillar 5 — Retrieval Evaluation

**Question:** Does the quantized representation remain useful for vector retrieval?

| Experiment | Runner | Status |
| --- | --- | --- |
| FAISS Evaluation | `10_faiss_evaluation.py` | Complete for normalized-SIFT cosine/IP |

Key findings (rate-matched normalized SIFT, cosine/IP, 20k vectors, 5 seeds):

| Bits/vector | PQ Recall@10 | OPQ Recall@10 | TurboQuant Recall@10 |
| ---: | ---: | ---: | ---: |
| 128 | 0.457 | 0.401 | 0.352 |
| 256 | 0.616 | 0.568 | 0.364 |
| 512 | 0.817 | 0.831 | 0.684 |

At 256 and 512 bits, data-dependent PQ/OPQ achieve higher recall than the current
data-oblivious TurboQuant-inspired implementation. TurboQuant quantizer setup is
sub-second versus seconds to minutes of PQ/OPQ training, and resident index
storage is rate-matched, but its
compact-code scan is slower than optimized FAISS kernels.

**Important:** SIFT1M is canonically an L2 benchmark. These results use row-normalized
vectors and inner-product search (cosine/IP). They are not directly comparable with
canonical SIFT1M L2 figures. Full results with uncertainty quantification are in
`results/turboquant_inspired/phase_08_faiss_rate_matched/`.

## Reproducibility and Engineering

| Area | Status |
| --- | --- |
| Test suite (99 tests) | Complete |
| Type checking (strict mypy) | Complete |
| Linting (ruff) | Complete |
| CI (tests, lint, type-check) | Complete |
| Result persistence (JSON/JSONL/CSV) | Complete |
| Multi-seed statistics with confidence intervals | Phase 8 and Phase 9; earlier phases are mostly single-seed |
| Corrected nearest-level reruns | Complete |

## Full paper reproduction remains out of scope

The following require additional research engineering, external datasets, or
independent validation and are not represented as complete:

- RaBitQ implementation and comparison.
- Licensed or user-supplied datasets at paper scale (SIFT, GIST, Deep, embeddings).
- Paper-specific optimized asymmetric-distance kernels and production latency
  measurements.
- Reproduction of named paper figures and tables against exact protocols.
- Theoretical error-bound experiments.
- Canonical SIFT1M L2 evaluation.

The repository provides dataset loaders, rate-matched benchmark configuration,
compact-code distance evaluation, multi-seed statistics, and component-reproduction
runners for this future work.

## Project Completion Criteria

The project is complete when:

- The selected TurboQuant-inspired mechanisms are implemented.
- The mathematical assumptions are experimentally examined.
- Component ablations are available.
- Rate-distortion behavior is characterized.
- Physical packing is measured.
- Retrieval behavior is evaluated against external baselines.
- Negative results are documented honestly.
- Current results are reproducible.
- Limitations are explicit.

Completion is NOT defined by TurboQuant outperforming PQ/OPQ on any specific benchmark.
