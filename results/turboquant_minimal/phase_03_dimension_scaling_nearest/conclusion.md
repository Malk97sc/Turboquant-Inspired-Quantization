# Phase 3 Dimension Scaling -- Conclusion

- **Dimensions:** 128, 256, 512, 768, 1024, 1536, 3072
- **Bitwidth:** 4 bits (16 reconstruction levels)
- **Source:** 1000 normalized Gaussian vectors per dimension (seed 42)
- **Rotation:** fixed seed 42
- **Quantizer:** uniform scalar, nearest-level assignment, range +-4/sqrt(d)

## Research question

How does reconstruction quality change with vector dimensionality when the
bitwidth per coordinate is held constant?

## Motivation

TurboQuant quantizes each coordinate independently after random rotation.
If the rotated coordinates follow the theoretical model -- approximately
Gaussian with variance 1/d -- then increasing dimension should improve mean
per-vector code coverage while leaving relative reconstruction quality nearly
constant. This experiment measures those quantities and marginal moments.

## Experimental design

At each dimension, 1000 normalized Gaussian vectors are generated, rotated,
quantized at 4 bits per coordinate, and reconstructed. In addition to
reconstruction metrics (cosine, MSE, relative L2 error), the experiment
measures the empirical mean, standard deviation, skewness, and excess
kurtosis of the rotated coordinates and compares the empirical standard
deviation against the theoretical value 1/sqrt(d).

## Results

| Dim | Cosine | MSE | Emp Std | Theo Std | Skew | Ex Kurt | Code Util |
|-----|--------|-----|---------|----------|------|---------|-----------|
| 128 | 0.9885 | 1.80e-04 | 0.08805 | 0.08839 | -0.010 | -0.046 | 0.654 |
| 256 | 0.9884 | 9.07e-05 | 0.06237 | 0.06250 | +0.002 | -0.031 | 0.710 |
| 512 | 0.9884 | 4.55e-05 | 0.04415 | 0.04419 | -0.003 | -0.018 | 0.765 |
| 768 | 0.9884 | 3.03e-05 | 0.03606 | 0.03608 | -0.002 | -0.010 | 0.794 |
| 1024 | 0.9884 | 2.27e-05 | 0.03124 | 0.03125 | -0.001 | -0.014 | 0.812 |
| 1536 | 0.9884 | 1.52e-05 | 0.02551 | 0.02552 | -0.004 | -0.004 | 0.840 |
| 3072 | 0.9884 | 7.58e-06 | 0.01804 | 0.01804 | +0.002 | -0.003 | 0.886 |

The empirical standard deviation matches the theoretical 1/sqrt(d) prediction
to within 0.4% at d=128, improving to 0.02% at d=3072.

## Figure guide

### Figure 1 -- Dimension versus distortion

![Cosine similarity and MSE versus dimension at fixed 4-bit rate.](figures/figure_01_dimension_vs_distortion.png)

**What to look at.** The top panel plots mean cosine similarity against
dimension with error bars. The bottom panel plots mean MSE against dimension.

**Observed pattern.** Cosine similarity stays nearly flat around `0.9884`
across the full 128 to 3072 dimension sweep. MSE decreases steadily as
dimension increases.

**Interpretation.** Relative reconstruction quality is approximately
dimension-invariant for this normalized-Gaussian 4-bit setup, while the
reported per-coordinate MSE falls because the same vector-level error is being
averaged over more coordinates.

**Caveat.** The declining MSE should not be interpreted as a separate gain in
vector-level fidelity.

### Figure 2 -- Dimension versus Gaussianity scale

![Empirical coordinate standard deviation versus the theoretical 1/sqrt(d) scale.](figures/figure_02_dimension_vs_gaussianity.png)

**What to look at.** The x-axis is dimension, and the y-axis is coordinate
standard deviation on log-scaled axes. The two curves compare the empirical
rotated-coordinate standard deviation with the theoretical `1/sqrt(d)` value.

**Observed pattern.** The empirical and theoretical curves lie almost exactly on
top of each other across the full sweep.

**Interpretation.** The implementation preserves the expected dimension-scaled
coordinate variance after normalization and rotation.

**Caveat.** Agreement in second-moment scale is largely enforced by the
normalize-then-rotate protocol and is not by itself a full Gaussianity test.

### Figure 3 -- Dimension versus utilization

![Mean code utilization versus dimension.](figures/figure_03_dimension_vs_utilization.png)

**What to look at.** The x-axis is dimension, and the y-axis is mean per-vector
code utilization with error bars.

**Observed pattern.** Utilization rises from about `0.65` at `d=128` to about
`0.89` at `d=3072`.

**Interpretation.** Larger vectors provide more coordinate samples from the same
marginal distribution, so more of the uniform codebook is touched within a
single vector.

**Caveat.** This occupancy result is specific to the fixed-range 4-bit uniform
quantizer and need not transfer to non-uniform quantizers.

### Figure 4 -- Higher-order Gaussianity moments

![Skewness and excess kurtosis versus dimension.](figures/figure_04_gaussianity_moments.png)

**What to look at.** The upper panel plots skewness against dimension, and the
lower panel plots excess kurtosis against dimension. The dashed horizontal line
marks zero for each moment.

**Observed pattern.** Skewness stays close to zero throughout. Excess kurtosis
moves overall toward zero as dimension grows, but the finite-sample sequence is
not perfectly monotonic.

**Interpretation.** Higher-order diagnostics are broadly consistent with
increasingly Gaussian-looking coordinate marginals at larger dimensions.

**Caveat.** The error bars remain wide at lower dimensions, so the figure
supports qualitative compatibility with the theory rather than a formal
convergence claim.

## Interpretation

Reconstruction quality is approximately dimension-invariant when measured by
cosine similarity: all tested dimensions from 128 to 3072 produce cosine near
0.9884. This shows that relative reconstruction behavior is stable across the
tested dimensions for this normalized-Gaussian source and 4-bit configuration.

The MSE decrease with dimension (1.80e-04 at d=128 to 7.58e-06 at d=3072)
follows from reporting vector squared error as a mean over d coordinates while
relative vector error stays nearly constant. It should not be interpreted as
better relative reconstruction at higher dimensions.

The measured excess kurtosis changes from -0.046 at d=128 to -0.003 at d=3072,
with small non-monotonic variation between tested points. This finite-range
trend is consistent with the known sphere-coordinate marginal approaching a
Gaussian; it does not empirically establish asymptotic convergence.

Code utilization also improves with dimension because more coordinates mean
more samples drawn from each marginal distribution, filling the quantization
bins more completely. At d=128, only 65% of the 16 available reconstruction
levels are used on average; at d=3072, 89% are used.

## Robustness

The approximately constant cosine similarity holds across the tested 24x
dimension range. The moment trend is compatible with the high-dimensional
sphere model, subject to a single source family, bitwidth, and seed.

The code utilization improvement with dimension is expected but specific to
the uniform quantizer; non-uniform quantizers designed for Gaussian sources
would show different utilization patterns.

## Relation to theory

The empirical per-vector coordinate standard deviation agrees with 1/sqrt(d)
to within 0.4% over the tested range. Since normalization fixes total squared
norm and orthogonal rotation preserves it, this agreement primarily verifies
the implementation's norm preservation and small coordinate means; it is not
independent evidence of Gaussian shape.

The approach of skewness and excess kurtosis to zero with increasing
dimension is consistent with the concentration-of-measure phenomenon: high-
dimensional random projections tend toward Gaussian marginals.

## Implications for TurboQuant

The dimension-invariant cosine similarity has a direct design implication:
the TurboQuant dimensional scaling primarily affects aggregate MSE through
the 1/d factor, not per-coordinate quantization quality. The practical
benefit of higher dimensions in a TurboQuant pipeline is better codebook
utilization and more Gaussian-like coordinate distributions, not
fundamentally lower per-coordinate error.

The observed scale supports using a clipping range proportional to 1/sqrt(d)
for this normalized-Gaussian regime. It does not establish that the fixed
four-standard-deviation range is optimal, or correct for every normalized
source and dimension.

## Limitations

- Single source distribution (Gaussian). Real embedding vectors may not
  follow the unit-sphere Gaussian distribution, and the dimension-invariant
  cosine property may not generalize.
- Single bitwidth (4 bits). The dimension-scaling behavior may differ at
  very low or very high bitwidths.
- Single rotation seed. The variance of the reconstruction metrics across
  rotation seeds is partially characterized by Phase 1 at 512 dimensions but
  not across the full dimension range.
- The experiment measures within-distribution reconstruction, not
  cross-distribution generalization or retrieval quality.

## Conclusion

The TurboQuant pipeline produces dimension-invariant normalized
reconstruction quality at 4 bits for Gaussian source vectors. Cosine
similarity remains at approximately 0.9884 from 128 to 3072 dimensions. The
rotated coordinates follow the theoretical N(0, 1/d) distribution with
increasing accuracy as dimension grows, validating the dimension-scaled
quantizer design. Higher dimensions provide better codebook utilization and
more Gaussian coordinate distributions without changing per-coordinate
quantization error.

*Generated on 2026-08-07. Reproducible via `uv run experiments/03_dimension_scaling.py`.*
