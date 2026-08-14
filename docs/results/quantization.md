# Quantization Results

## Rotation and Gaussianity

- Normalized-Gaussian coordinates are close to the finite-sphere marginal and
  its $N(0,1/d)$ approximation over dimensions 128--3072 (Phase 5a). This
  rotationally invariant source does not isolate a causal effect of rotation.
- Empirical standard deviation matches $1/\sqrt{d}$ across dimensions
  128--3072. Unit normalization fixes the pooled second moment, so this checks
  scale and implementation rather than Gaussian shape (Phase 3, Phase 5a).
- Skewness remains near zero; excess kurtosis approaches zero as dimension
  increases (from -0.046 at d=128 to -0.003 at d=3072) (Phase 5a).
- In the updated Phase 1 isolation studies at 512 dimensions and 4 bits,
  fixed-input/vary-rotation and fixed-rotation/vary-input both produce cosine
  means near 0.98837 and MSE means near 4.54e-05, with very similar standard
  deviations. This supports local stability while separating the two
  variability sources.
- Reconstruction quality is dimension-invariant: cosine near 0.9884 from
  d=128 to d=3072 at 4 bits (Phase 3).

![Phase 3 empirical versus theoretical coordinate scale](../assets/figures/phase-03-dimension-gaussianity.png)

This figure is the cleanest scale check behind the Gaussianity claims. The
empirical rotated-coordinate standard deviation closely follows the theoretical
`1/sqrt(d)` curve across the archived dimension sweep.

## Quantizer Comparison

- Source-matched non-uniform quantization (Lloyd-Max, spherical-density)
  provides the dominant distortion reduction at low bitrates: 2.4--5.4x
  MSE reduction vs uniform at 2--4 bits, converging at 8 bits (Phase 4,
  Phase 7).
- Spherical-density and Gaussian Lloyd-Max codebooks are numerically close:
  mean MSE differs by at most 0.22% across 72 Phase 7 conditions. Across 66
  Phase 9 matched conditions, mean absolute relative normalized-MSE difference
  is 0.074%, with individual differences from -0.65% to +0.47%.
- The optimized-range uniform baseline captures a substantial fraction of
  the Lloyd-Max benefit (2.96x vs 3.00x at 2 bits) through range
  optimization alone (Phase 4).
- The 5-bit condition has cosine 0.9972 and a nominal 6.4x logical payload
  reduction versus FP32; no application-independent optimum was tested.

![Phase 4 quantizer rate-distortion tradeoff](../assets/figures/phase-04-rate-distortion.png)

The fixed-range uniform baseline is visibly separated from the optimized and
non-uniform alternatives at low rate. By 8 bits the curves nearly merge, which
is why the project interprets quantizer design as a low-rate effect first.

## Codebook Behavior

- Rotation increases sparse-source entropy 12.2x at 4 bits and makes the
  reported occupancy diagnostics close to the Gaussian baseline (Phase 5c).
- Unique-code occupancy substantially overstates useful codebook usage for
  unrotated sparse vectors (Phase 5c).
- Without rotation, adding bits to sparse sources is largely wasted: at
  d=1536, 8 bits, unrotated MSE is 3624x larger than rotated (Phase 5b).

![Phase 5 rotation ablation rate-distortion comparison](../assets/figures/phase-05-rotation-rate-distortion.png)

The rotation ablation makes the source-mismatch story visible: for the tested
sparse generator, the rotated curves share a common low-distortion band while
the unrotated curves separate sharply upward with dimension.

## Calibration

- Global norm calibration (Norm-Calibrated TurboQuant, a repository-defined
  extension rather than a paper variant) has negligible average effect: scale
  factors remain within 0.3% of unity; individual-condition mean-MSE changes
  range from a 0.20% reduction to a 0.01% increase (Phase 7).
- Per-vector unit renormalization eliminates norm error but harms MSE at
  1--2 bits, has mixed effects at 3 bits, and helps across tested conditions
  from 4 bits upward (Phase 9).

## TQ Component Comparison

The central finding across the quantization experiments (Phases 4, 7, 9) is
that the measured effects of sparse-source rotation and low-rate non-uniform
scalar quantization are much larger than differences between the tested
spherical-density and Gaussian codebooks. The spherical-density and calibration
variants provide no material mean-MSE advantage in these evaluation regimes;
this is not a universal equivalence or optimality result.

![Phase 7 MSE gain over the uniform baseline](../assets/figures/phase-07-mse-gain.png)

![Phase 9 normalized MSE on real SIFT](../assets/figures/phase-09-real-sift-normalized-mse.png)

Phase 7 shows that the main aggregate gain comes from leaving the uniform
baseline, while Phase 9 confirms the same ordering on a real-vector SIFT
condition and keeps the spherical-versus-Gaussian codebook gap visually small.

See individual experiment pages and their detailed conclusion reports for
full evidence.
