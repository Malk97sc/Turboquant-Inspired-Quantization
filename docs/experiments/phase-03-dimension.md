# Phase 3 -- Dimension Scaling

## Purpose

Test how the same 4-bit uniform pipeline behaves as ambient dimension grows, and
separate metric changes caused by normalization from changes caused by
reconstruction quality.

## Research Question

How do distortion, code utilization, and coordinate-distribution diagnostics
change across dimensions 128 to 3072?

## Methodology Summary

The experiment evaluates one normalized-Gaussian source across seven
dimensions, keeping the 4-bit nearest-level uniform quantizer fixed while
measuring MSE, cosine similarity, utilization, skewness, excess kurtosis, and
empirical-versus-theoretical standard deviation.

## Protocol

- 1,000 evaluation vectors per dimension
- seed 42
- dimensions `128, 256, 512, 768, 1024, 1536, 3072`
- 4-bit fixed-range uniform quantizer
- nearest-level assignment

## Authoritative Result

`results/turboquant_inspired/phase_03_dimension_scaling_nearest/conclusion.md`

## What This Experiment Establishes

- Cosine similarity stays near 0.9884 across the tested 24x dimension range.
- Empirical coordinate standard deviation matches `1/sqrt(d)` very closely,
  which is consistent with unit normalization and orthogonal norm preservation.
- Per-coordinate MSE falls like `1/d`, while relative vector error remains
  approximately stable; this is a normalization effect, not evidence that the
  quantizer becomes intrinsically more accurate.
- Mean per-vector code utilization increases with dimension, and higher-moment
  diagnostics move toward but do not monotonically reach Gaussian values.

## Limitations

- One source distribution and one seed.
- One fixed 4-bit uniform quantizer.
- The coordinate diagnostics are descriptive and do not establish formal
  Gaussianity.

## Representative Figure

![Phase 3 dimension versus distortion](../assets/figures/phase-03-dimension-distortion.png)

The top panel shows cosine similarity staying nearly flat near `0.9884` across
dimensions 128 to 3072, while the lower panel shows per-coordinate MSE falling
with dimension. That combination is why this phase is interpreted as a scaling
and normalization result rather than a pure accuracy gain.

## Artifacts

`results/turboquant_inspired/phase_03_dimension_scaling_nearest/`
