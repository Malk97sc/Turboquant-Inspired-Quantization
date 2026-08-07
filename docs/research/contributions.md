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

11 controlled experiments spanning mathematical validation, quantizer comparison,
component ablation, physical compression, and retrieval evaluation. All experiments
use multi-seed statistics with confidence intervals.

## Findings

- Random rotation produces approximately Gaussian coordinate distributions across
  diverse input sources.
- Source-matched quantization (Lloyd-Max, spherical-density) provides the dominant
  distortion reduction at low bitrates.
- Rotation is critical for structured/sparse inputs but marginal for already-Gaussian
  sources.
- On the evaluated normalized-SIFT cosine/IP benchmark, data-dependent PQ/OPQ achieve
  higher recall than the current data-oblivious TurboQuant implementation at matched
  bit budgets.
- Full findings in [Results](../results/overview.md).

## Reproducibility

All experiments are reproducible via documented commands with fixed seeds. Results
are versioned and provenance is tracked. See the
[Reproduction Guide](../reproduction/getting-started.md).
