# Phase 5 Gaussianity Analysis -- Conclusion

- **Configuration:** normalized Gaussian vectors with random orthogonal rotation (seed 42)
- **Sample size:** 1000 vectors evaluated at each dimension
- **Dimensions:** 128, 256, 512, 768, 1024, 1536, 3072
- **Reference distribution:** $N(0, 1/d)$
- **Metrics:** mean, standard deviation, skewness, excess kurtosis, normality test, KS test

## 1. Main Result

The pooled coordinate distributions are close to the finite-dimensional sphere
marginal and to its $N(0, 1/d)$ approximation over dimensions 128--3072.
Coordinate means and skewness are near zero, and excess kurtosis shows an
overall movement toward zero with dimension.

The standard deviation agrees with $1/\sqrt d$ to displayed precision. Because
every input vector is normalized and orthogonal rotation preserves its norm,
the pooled second moment is fixed at $1/d$ by construction. This check verifies
the scale and implementation but is not independent evidence of Gaussian shape.

## 2. Summary Statistics

| Dimension | Mean | Empirical Std | Skewness | Excess Kurtosis | Normal-test p | KS Statistic | KS p | Coordinates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | -1.804e-04 | 0.088388 | -0.0096 | -0.0440 | 0.0018 | 0.0030 | 0.2054 | 128000 |
| 256 | -8.297e-06 | 0.062500 | 0.0020 | -0.0294 | 0.0081 | 0.0016 | 0.5243 | 256000 |
| 512 | -2.448e-05 | 0.044194 | -0.0029 | -0.0175 | 0.0252 | 0.0015 | 0.2125 | 512000 |
| 768 | 1.320e-05 | 0.036084 | -0.0018 | -0.0098 | 0.1725 | 0.0007 | 0.8028 | 768000 |
| 1024 | -1.112e-05 | 0.031250 | -0.0012 | -0.0141 | 0.0123 | 0.0007 | 0.6574 | 1024000 |
| 1536 | 9.632e-06 | 0.025516 | -0.0040 | -0.0039 | 0.0810 | 0.0007 | 0.5293 | 1536000 |
| 3072 | -6.574e-06 | 0.018042 | 0.0019 | -0.0030 | 0.2198 | 0.0006 | 0.2984 | 3072000 |

## 3. Figures

### Rotated coordinate histograms

![Rotated coordinate histograms](figures/figure_01_histogram_gaussian_overlay.png)

**Interpretation:** The empirical histograms closely follow the theoretical Gaussian density $N(0, 1/d)$. The distribution is centered near zero at every dimension, and the width shrinks with the expected $1/\sqrt d$ scaling.

### Dimension vs skewness

![Dimension vs skewness](figures/figure_02_dimension_vs_skewness.png)

**Interpretation:** Skewness remains close to zero across all dimensions. This indicates that the rotated coordinate distribution is symmetric and does not show meaningful directional bias.

### Dimension vs excess kurtosis

![Dimension vs excess kurtosis](figures/figure_03_dimension_vs_excess_kurtosis.png)

**Interpretation:** Excess kurtosis has an overall movement toward zero as
dimension increases, with a non-monotonic step at d=1024. This finite-range
pattern is consistent with the exact sphere marginal approaching Gaussian.

### Empirical vs theoretical standard deviation

![Empirical vs theoretical standard deviation](figures/figure_04_empirical_vs_theoretical_std.png)

**Interpretation:** The empirical standard deviation visually overlaps the
$1/\sqrt d$ curve. This is expected from unit normalization and norm-preserving
rotation and should not be treated as a Gaussianity test.

### QQ plot against Gaussian distribution

![QQ plot](figures/figure_05_qq_plot_gaussian.png)

**Interpretation:** The QQ plots lie close to the diagonal, with only small finite-sample deviations in the tails. This supports the claim that the Gaussian approximation is adequate for scalar quantizer design.

## 4. Analysis

For normalized Gaussian inputs, both the input and rotated vectors are uniform
on the unit sphere. The experiment characterizes that rotationally invariant
source; it does not show that rotation caused the observed shape. The small
skewness, sphere-consistent negative excess kurtosis, histograms, and QQ plots
support use of a Gaussian marginal approximation in the tested range.

The higher-order moments also support the approximation. Skewness remains near
zero, and the endpoints of the excess-kurtosis series change from -0.044 to
-0.003. The non-monotonic intermediate values prevent a claim of measured
monotonic convergence.

The omnibus normality test rejects its Gaussian null at the 0.05 threshold for
d=128, 256, 512, and 1024, and does not reject at d=768, 1536, or 3072. The KS
test does not reject at any tested dimension. Neither result proves Gaussianity:
coordinates pooled from each normalized vector are dependent, violating the
tests' independent-sample assumption, and the large sample counts make tiny
departures detectable. These p-values are descriptive diagnostics; effect
sizes and graphical agreement are more relevant here.

## 5. Key Findings

- The empirical standard deviation follows $1/\sqrt d$ across all tested dimensions.
- Rotated coordinates remain centered near zero.
- Skewness stays near zero, indicating a symmetric coordinate distribution.
- Excess kurtosis approaches zero as dimension increases.
- QQ plots and KS statistics support the Gaussian approximation.
- The measured shapes are consistent with using a dimension-scaled Gaussian
  approximation in the evaluated normalized-Gaussian regime.

## 6. Relationship to Quantizer Design

The histogram, QQ, skewness, and kurtosis figures characterize the marginal
shape. The standard-deviation plot checks the expected dimension-dependent
scale, although that scale is imposed by normalization. Together they support,
but do not uniquely justify or optimize, a symmetric Gaussian prior with scale
proportional to $1/\sqrt d$ for this source.

The experiment does not imply that uniform reconstruction levels are optimal. A Gaussian source concentrates probability near zero, so equal-width bins allocate more resolution to low-probability tails than a source-matched design. This is consistent with Phase 4, where Lloyd-Max moves reconstruction levels toward the high-density region and has lower measured MSE at low rates.

## 7. Limitations

- The input vectors are normalized Gaussian samples, which are rotationally invariant before the explicit rotation. This experiment characterizes agreement with the spherical coordinate law, not the benefit of rotation for structured data.
- Coordinates from the same normalized vector are not statistically independent even when their marginal distributions are close to Gaussian.
- Millions of aggregated coordinates make formal hypothesis tests sensitive to negligible deviations; effect sizes and graphical agreement are more informative than p-values alone.
- Only one random seed and synthetic source family are used. Real embeddings may exhibit anisotropy, correlated subspaces, heavier tails, or non-unit norms.
- The analysis evaluates a scalar marginal model and does not by itself establish reconstruction quality or nearest-neighbor recall.

## 8. Conclusion

For normalized Gaussian inputs at dimensions 128--3072, the pooled rotated
coordinate marginals are close to the finite-sphere law and its $N(0,1/d)$
approximation by the reported effect-size and graphical diagnostics. The
experiment does not establish this for arbitrary normalized vectors or isolate
a causal effect of rotation.

This supports a dimension-scaled quantizer prior within the tested source
family. The rotation ablation separately measures reconstruction effects for a
specified sparse source.

*Statistics from 2026-08-07 regeneration (different random realization from original 2026-06-23 run). Scientific conclusions unchanged. Reproducible via `uv run experiments/05_gaussianity_analysis.py`.*
