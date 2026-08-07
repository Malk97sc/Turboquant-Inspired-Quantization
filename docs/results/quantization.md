# Quantization Results

## Rotation and Gaussianity

- Random rotation produces approximately Gaussian coordinate distributions
  ($N(0, 1/d)$) across diverse input sources (Phase 5a).
- Empirical standard deviation matches $1/\sqrt{d}$ to within 0.4% across
  dimensions 128--3072, improving to 0.02% at d=3072 (Phase 3, Phase 5a).
- Skewness remains near zero; excess kurtosis approaches zero as dimension
  increases (from -0.046 at d=128 to -0.003 at d=3072) (Phase 5a).
- Reconstruction quality is stable across rotation seeds: cosine 0.9882 +/-
  0.0004 at 512 dimensions, 4 bits (Phase 1).
- Reconstruction quality is dimension-invariant: cosine near 0.9884 from
  d=128 to d=3072 at 4 bits (Phase 3).

## Quantizer Comparison

- Source-matched non-uniform quantization (Lloyd-Max, spherical-density)
  provides the dominant distortion reduction at low bitrates: 2.4--5.4x
  MSE reduction vs uniform at 2--4 bits, converging at 8 bits (Phase 4,
  Phase 7).
- Spherical-density and Gaussian Lloyd-Max codebooks produce effectively
  equivalent quantizers: MSE differs by at most 0.2% across 72 conditions
  spanning dimensions, bitwidths, and sources (Phase 7). Phase 9 confirms
  this on real SIFT data: mean normalized-MSE difference within 0.1%.
- The optimized-range uniform baseline captures a substantial fraction of
  the Lloyd-Max benefit (2.96x vs 3.00x at 2 bits) through range
  optimization alone (Phase 4).
- 5-bit quantization offers a strong balance between quality and
  compression: cosine 0.9972, 6.4x compression vs FP32 (Phase 2).

## Codebook Behavior

- Rotation transforms sparse-source code distributions to match Gaussian
  baselines: entropy increases 12.2x at 4 bits (Phase 5c).
- Unique-code occupancy substantially overstates useful codebook usage for
  unrotated sparse vectors (Phase 5c).
- Without rotation, adding bits to sparse sources is largely wasted: at
  d=1536, 8 bits, unrotated MSE is 3624x larger than rotated (Phase 5b).

## Calibration

- Global norm calibration (TurboQuant+) has negligible average effect: scale
  factors cluster within 0.3% of unity, MSE change below 0.16% (Phase 7).
- Per-vector unit renormalization eliminates norm error but harms MSE at
  1--2 bits and modestly helps from 3 bits upward (Phase 9).

## TQ Component Equivalence

The central finding across the quantization experiments (Phases 4, 7, 9) is
that TurboQuant's reconstruction quality derives from two components:
random rotation (which regularizes the source distribution) and non-uniform
scalar quantization (which exploits the resulting approximately Gaussian
marginals). The TurboQuant-specific quantizer design (spherical-density)
and calibration step provide no measurable benefit over a simple Gaussian
Lloyd-Max quantizer in this implementation.

See individual experiment pages and their detailed conclusion reports for
full evidence.
