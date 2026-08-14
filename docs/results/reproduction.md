# Component Reproduction Results

## Phase 9 Multi-Factor Sweep

1,980 observations over dimensions 64--768, rates 1--8 bits/dim, five seeds
(40--44), Gaussian/sparse/real SIFT sources. 2,048 evaluation vectors and
512 calibration vectors per synthetic condition.

### Dominant Factors (in order of observed impact)

1. **Source-matched quantization:** Gaussian Lloyd-Max and spherical-density
   quantizers reduce normalized MSE over rotated uniform by factors of
   approximately 29x at 1 bit, 5.3x at 2 bits, 3.0x at 3 bits, and 2.3x at
   4 bits on real SIFT. Benefit decays with rate; converges at 8 bits.

2. **Rotation:** Large measured effect for the tested sparse source (3.6x MSE
   increase when removed at 1 bit, 30.9x at 4 bits). Within about 1% of neutral
   for isotropic Gaussian sources.
   Modest but measurable effect on SIFT: 1.89x MSE increase at 1 bit,
   1.22x at 4 bits.

3. **Codebook comparison:** Across 66 matched conditions, spherical-density and
   Gaussian Lloyd-Max have a 0.074% mean absolute relative normalized-MSE
   difference; individual values range from -0.65% to +0.47%.

4. **Calibration:** Global norm calibration changes normalized MSE by less
   than 0.12% on average. Per-vector unit renormalization preserves cosine and
   eliminates norm error, but harms MSE at 1--2 bits, is mixed at 3 bits, and
   helps across the tested conditions from 4 bits upward.

### Key Numerical Results (SIFT, 128 dimensions)

| Bits | Lloyd-Max (rotated) MSE | Uniform (rotated) MSE | Ratio |
|------|------------------------|---------------------|-------|
| 1 | 0.366 | 10.630 | 29.0x |
| 2 | 0.120 | 0.638 | 5.3x |
| 4 | 0.0103 | 0.0237 | 2.3x |
| 8 | 0.00011 | 0.00011 | 1.0x |

![Phase 9 normalized MSE on real SIFT](../assets/figures/phase-09-real-sift-normalized-mse.png)

### Agreement Across Sources

After rotation, Gaussian, sparse, and SIFT sources show numerically close
Gaussian-versus-spherical codebook results on average, with finite individual
differences. Phase 9 does not establish distributional equivalence or
generalization beyond these sources.

![Phase 9 sparse-source code entropy at 768 dimensions](../assets/figures/phase-09-sparse-768d-code-entropy.png)

## Scope

This is a **component reproduction**, not a full paper reproduction. The
paper's QJL residual stage and unbiased inner-product estimator remain absent,
so these results concern the implemented stage-1 components only. The
following paper components are explicitly not reproduced:

- RaBitQ implementation and comparison
- Paper-specific optimized asymmetric-distance kernels
- Production latency measurements
- Canonical SIFT1M L2 evaluation
- Reproduction of named paper figures and tables against exact protocols

The 8-bit decoder overflow bug discovered during this run is documented in
the result directory with a fix and regression test.

Detailed report at `results/turboquant_inspired/phase_09_component_reproduction/phase09_full_components_sift_20260804/conclusion.md`

## Artifacts

`results/turboquant_inspired/phase_09_component_reproduction/`
