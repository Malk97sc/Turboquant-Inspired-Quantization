# Phase 3 -- Dimension Scaling

**Question:** How does vector dimensionality affect quantization error and codebook
behavior?

**Pillar:** 1 -- Mathematical Foundations

## Method

Evaluate the 4-bit pipeline across dimensions 128 to 3072 (1000 vectors per
dimension, seed 42), measuring distortion, code utilization, and Gaussianity
metrics (skewness, excess kurtosis, empirical vs theoretical standard deviation).

**Configuration:** Dimensions [128, 256, 512, 768, 1024, 1536, 3072], 4-bit
uniform quantizer, nearest-level assignment.

## Key Findings

- Reconstruction quality (cosine similarity) is approximately dimension-invariant:
  cosine remains near 0.9884 across the 24x range from 128 to 3072 dimensions.
- Empirical standard deviation matches the theoretical $1/\sqrt{d}$ prediction
  to within 0.4% at d=128, improving to 0.02% at d=3072.
- MSE decreases as 1/d (1.80e-04 at d=128 to 7.58e-06 at d=3072) -- this is a
  dimensionality effect on the aggregate metric, not improved per-coordinate
  quantization.
- Codebook utilization improves with dimension (65% at d=128 to 89% at d=3072).
- Gaussianity improves: skewness remains near zero across all dimensions, excess
  kurtosis approaches zero as dimension increases.

## Interpretation

The dimension-invariant cosine similarity confirms that per-coordinate
quantization error is stable across dimensions for normalized Gaussian sources.
Higher dimensions improve codebook coverage and Gaussianity without changing the
fundamental per-coordinate error. The 1/sqrt(d) standard deviation law is
validated to high precision.

## Detailed Report

Detailed report at `results/turboquant_minimal/phase_03_dimension_scaling_nearest/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_03_dimension_scaling_nearest/`
