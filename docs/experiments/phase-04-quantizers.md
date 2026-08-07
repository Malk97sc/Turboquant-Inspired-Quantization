# Phase 4 -- Quantizer Comparison

**Question:** How do uniform, optimized-uniform, and Lloyd-Max quantizers compare
across bitrates?

**Pillar:** 2 -- Quantization Study

## Method

Compare four quantizer strategies on rotated 1536-dimensional Gaussian vectors:
fixed-range uniform, optimized-range uniform (Monte Carlo range selection),
Gaussian-fitted Lloyd-Max, and sample-fitted Lloyd-Max (256 calibration vectors).
All methods share the same rotation matrix and evaluation vectors.

**Configuration:** 1536 dimensions, bitwidths [2, 3, 4, 5, 6, 8], 1000
evaluation vectors, 256 calibration vectors.

## Key Findings

- Gaussian Lloyd-Max reduces MSE by 3.00x at 2 bits, 2.40x at 4 bits, and
  1.00x at 8 bits (convergence at high rates) relative to fixed-range uniform.
- Optimized-uniform captures most of the Lloyd-Max benefit through range
  optimization alone: 2.96x at 2 bits vs 3.00x for Lloyd-Max.
- Gaussian-fitted and sample-fitted Lloyd-Max produce MSE values within 1%
  of each other at all bitwidths. The Gaussian model with variance 1/d is
  accurate enough to design effective quantizers without calibration data.
- All methods converge at 8 bits where quantization granularity is fine enough
  that level placement no longer matters.

## Interpretation

Source-matched non-uniform quantization provides the dominant distortion
reduction at low bitrates. The benefit decays smoothly with bitrate and
disappears by 8 bits. Range optimization alone captures a substantial
fraction of the benefit. The equivalence of Gaussian and learned Lloyd-Max
supports the data-oblivious design principle: calibration data is unnecessary
for quantizer design on this source distribution.

## Detailed Report

Detailed report at `results/turboquant_minimal/phase_04_quantizer_comparison_nearest/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_04_quantizer_comparison_nearest/`
