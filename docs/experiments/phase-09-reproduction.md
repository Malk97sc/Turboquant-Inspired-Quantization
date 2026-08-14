# Phase 9 -- Component Reproduction

## Purpose

Decompose which implemented TurboQuant components materially change measured
error and code behavior when the source, rate, and dimension vary together.

Norm-Calibrated TurboQuant is a repository-defined global-scale extension, not
a paper-defined TurboQuant variant.

## Research Question

Across Gaussian, sparse, and real SIFT inputs, which components dominate the
measured outcome: quantizer choice, rotation, held-out calibration, or
per-vector unit renormalization?

## Methodology Summary

This phase runs a multi-factor sweep over six pipelines: rotated uniform,
rotated Gaussian Lloyd-Max, spherical without rotation, spherical with
rotation, spherical with held-out calibration, and spherical with unit
renormalization. Synthetic Gaussian and sparse sources are tested over five
dimensions; real SIFT is evaluated at its native 128 dimensions.

## Protocol

- datasets: normalized Gaussian, normalized sparse, real SIFT
- dimensions `64, 128, 256, 512, 768` for synthetic sources
- 128 dimensions for real SIFT
- bitwidths `1, 2, 3, 4, 6, 8`
- seeds `40, 41, 42, 43, 44`
- 2,048 evaluation vectors per run
- 512 calibration vectors for synthetic calibration steps

## Authoritative Result

`results/turboquant_inspired/phase_09_component_reproduction/phase09_full_components_sift_20260804/conclusion.md`

## What This Experiment Establishes

- On real SIFT, the dominant low-rate gain is the move from rotated uniform to
  source-matched non-uniform quantization: 29.0x, 5.3x, 3.0x, and 2.3x
  normalized-MSE improvement at 1, 2, 3, and 4 bits.
- Rotated spherical and rotated Gaussian Lloyd-Max codebooks remain extremely
  close in mean normalized MSE: signed mean relative difference `-0.054%`, mean
  absolute difference `0.074%`, condition range `-0.65%` to `+0.47%`.
- Removing rotation has little effect for the tested isotropic Gaussian source
  but large effects for the tested sparse source and measurable penalties on
  real SIFT.
- Held-out global calibration changes normalized MSE very little on average,
  while unit renormalization trades MSE for norm preservation at low rates and
  begins helping consistently only from 4 bits upward.

## Limitations

- This is a component reproduction, not a full paper reproduction.
- The paper's QJL residual stage and unbiased inner-product estimator are not
  implemented; this phase analyzes the stage-1 components only.
- RaBitQ, canonical SIFT1M L2, paper-specific kernels, and named paper
  figure/table protocols are out of scope.
- The large sparse rotation gains are specific to the tested sparse generator
  and implemented quantizer family.

## Representative Figures

### Real SIFT normalized MSE

![Phase 9 normalized MSE for real SIFT](../assets/figures/phase-09-real-sift-normalized-mse.png)

This figure shows the main component hierarchy on the real-vector condition:
moving away from rotated uniform is the large low-rate improvement, while the
rotated Gaussian and rotated spherical codebooks remain extremely close.

### Sparse-source code entropy

![Phase 9 code entropy for the sparse 768-dimensional condition](../assets/figures/phase-09-sparse-768d-code-entropy.png)

The entropy panel complements the MSE view by showing how strongly rotation
changes the effective use of the scalar alphabet for sparse vectors.

## Artifacts

`results/turboquant_inspired/phase_09_component_reproduction/`
