# Phase 5 -- Theory Validation

## Purpose

Connect the project’s theoretical motivation to measured coordinate behavior,
rotation sensitivity, and code-distribution diagnostics.

## Research Question

How well do rotated normalized-Gaussian coordinates match the finite-sphere or
Gaussian approximation, and what practical reconstruction or code-use changes
does rotation produce for the tested sparse source?

## Methodology Summary

Phase 5 is split into three authoritative result sets:

### 5a -- Gaussianity Analysis

Evaluates rotated normalized-Gaussian coordinates across dimensions 128--3072
using moment diagnostics, normality tests, histograms, and QQ plots.

### 5b -- Rotation Ablation

Compares reconstruction quality with and without random rotation for the tested
`sqrt(d)`-sparse source across dimensions 128--1536 and bitwidths 2--8.

### 5c -- Codebook Utilization

Measures entropy, effective-code utilization, occupancy, and per-vector code
coverage with and without rotation for Gaussian and sparse sources at 1536
dimensions.

## Protocol

- Phase 5a: 1,000 normalized-Gaussian vectors per dimension, dimensions
  `128, 256, 512, 768, 1024, 1536, 3072`
- Phase 5b: sparse source, dimensions `128, 256, 512, 768, 1024, 1536`,
  bitwidths `2, 3, 4, 5, 6, 8`
- Phase 5c: Gaussian and sparse sources at 1536 dimensions, bitwidths
  `2, 3, 4, 5, 6, 8`

## Authoritative Results

- `results/turboquant_inspired/phase_05_gaussianity_analysis/conclusion.md`
- `results/turboquant_inspired/phase_05_rotation_ablation_nearest/conclusion.md`
- `results/turboquant_inspired/phase_05_codebook_utilization_nearest/conclusion.md`

## What This Experiment Establishes

- Rotated normalized-Gaussian coordinates are numerically close to the tested
  finite-sphere or Gaussian model in variance and low-order moments, but the
  diagnostics do not prove Gaussianity.
- For the tested sparse generator and fixed `+-4/sqrt(d)` range, rotation can
  reduce MSE by very large factors, especially at high dimension and high rate.
- Rotation also changes code-distribution behavior: sparse entropy rises toward
  the Gaussian reference, while raw occupancy alone can overstate useful code
  use in the unrotated sparse case.

## Limitations

- Phase 5a studies normalized Gaussian inputs, which are already rotationally
  invariant at the vector level.
- Phase 5b uses one sparse generator and one fixed-range quantizer, so its
  large gains do not generalize automatically to every source or baseline.
- Phase 5c provides descriptive diagnostics, not a formal equivalence test
  between sparse and Gaussian rotated coordinates.

## Representative Figures

### Phase 5a -- Gaussianity scale

![Phase 5a empirical versus theoretical standard deviation](../assets/figures/phase-05-gaussianity-empirical-vs-theoretical-std.png)

This figure checks the `1/sqrt(d)` scale law directly. The overlap between
empirical and theoretical standard deviation supports the dimension-scaled
quantizer design used elsewhere in the repository.

### Phase 5b -- Rotation ablation

![Phase 5b rate-distortion comparison](../assets/figures/phase-05-rotation-rate-distortion.png)

The rotated sparse pipeline remains far below the unrotated one in MSE across
all dimensions. This is the clearest visual evidence that rotation matters when
it corrects a strong source-quantizer mismatch.

### Phase 5c -- Code-use efficiency

![Phase 5c quantization efficiency](../assets/figures/phase-05-codebook-quantization-efficiency.png)

The code-distribution diagnostics show why raw occupancy can be misleading.
Rotation increases effective use of the available alphabet for the sparse
source, bringing it closer to the Gaussian reference.

## Artifacts

- Gaussianity: `results/turboquant_inspired/phase_05_gaussianity_analysis/`
- Rotation ablation: `results/turboquant_inspired/phase_05_rotation_ablation_nearest/`
- Codebook: `results/turboquant_inspired/phase_05_codebook_utilization_nearest/`
