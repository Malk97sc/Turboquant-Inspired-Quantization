# Contributions

This project provides the following concrete artifacts:

## Implementation

- **Minimal codec** (`turboquant_minimal`): Educational implementation with a compact
  public API for encoding, decoding, and compact exact search.
- **Paper-oriented codec** (`turboquant_paper`): Full implementation with factory
  constructors, Lloyd-Max fitting, spherical-density quantization, norm calibration,
  and FAISS index adapters.
- **Shared utilities** (`common`): Metrics, statistics, bit packing, plotting,
  optimized-uniform quantizer, reporting framework.

## Experiments

11 experiment runners spanning mathematical diagnostics, quantizer comparison,
component ablation, physical compression, and retrieval evaluation. Phases 8 and
9 use multi-seed Student-t intervals; most earlier phases use a single fixed
rotation and report cross-vector or descriptive variation instead.

## Findings

- The tested rotated normalized sources have coordinate marginals close to the
  finite-sphere law and its Gaussian approximation, with documented departures.
- Source-matched quantization (Lloyd-Max, spherical-density) provides the dominant
  distortion reduction at low bitrates.
- Rotation has a large measured benefit for the tested sparse/fixed-range condition
  and is marginal for the isotropic Gaussian source.
- On the evaluated normalized-SIFT cosine/IP benchmark, data-dependent PQ/OPQ achieve
  higher recall than the current data-oblivious TurboQuant-inspired implementation at matched
  bit budgets.
- Full findings in [Results](../results/overview.md).

## Reproducibility

All experiments are reproducible via documented commands with fixed seeds. Results
are versioned and provenance is tracked. See the
[Reproduction Guide](../reproduction/getting-started.md).
