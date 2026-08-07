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

2. **Rotation:** Essential for sparse inputs (3.6x MSE increase when removed
   at 1 bit, 30.9x at 4 bits). Neutral for isotropic Gaussian sources.
   Modest but measurable effect on SIFT: 1.89x MSE increase at 1 bit,
   1.22x at 4 bits.

3. **Codebook convergence:** Spherical-density and Gaussian Lloyd-Max
   quantizers produce MSE values within 0.1% across all sources and
   dimensions. The specific quantizer design is not a distinguishing factor.

4. **Calibration:** Global norm calibration changes normalized MSE by less
   than 0.12% on average. Per-vector unit renormalization provides a modest
   benefit for cosine-preserving applications at 3+ bits but harms MSE at
   1--2 bits.

### Key Numerical Results (SIFT, 128 dimensions)

| Bits | Lloyd-Max (rotated) MSE | Uniform (rotated) MSE | Ratio |
|------|------------------------|---------------------|-------|
| 1 | 0.366 | 10.630 | 29.0x |
| 2 | 0.120 | 0.638 | 5.3x |
| 4 | 0.0103 | 0.0237 | 2.3x |
| 8 | 0.00011 | 0.00011 | 1.0x |

### Agreement Across Sources

After rotation, Gaussian, sparse, and SIFT sources produce near-identical
non-uniform quantizer behavior. The rotation step is effective at
regularizing all three tested source distributions, not just synthetic ones.

## Scope

This is a **component reproduction**, not a full paper reproduction. The
following paper components are explicitly not reproduced:

- RaBitQ implementation and comparison
- Paper-specific optimized asymmetric-distance kernels
- Production latency measurements
- Canonical SIFT1M L2 evaluation
- Reproduction of named paper figures and tables against exact protocols

The 8-bit decoder overflow bug discovered during this run is documented in
the result directory with a fix and regression test.

Detailed report at `results/turboquant_minimal/phase_09_component_reproduction/phase09_full_components_sift_20260804/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_09_component_reproduction/`
