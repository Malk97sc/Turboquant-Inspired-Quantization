# Phase 5 Gaussianity Analysis -- Conclusion

- **Configuration:** normalized Gaussian vectors with random orthogonal rotation
- **Sample size:** 1000 vectors evaluated at each dimension
- **Dimensions:** 128, 256, 512, 768, 1024, 1536, 3072
- **Reference distribution:** $N(0, 1/d)$
- **Metrics:** mean, standard deviation, skewness, excess kurtosis, normality test, KS test

## 1. Main Result

The Phase 5 Gaussianity Analysis confirms that rotated coordinates follow the expected $N(0, 1/d)$ scaling law. Empirical standard deviation matches $1/\sqrt d$ across all tested dimensions, the coordinate mean remains close to zero, skewness is negligible, and excess kurtosis moves toward zero as dimension increases.

The strongest validation is the standard deviation match: every tested dimension agrees with the theoretical value to the displayed precision. This directly supports the dimension-scaled quantizer range used in TurboQuant Minimal.

## 2. Summary Statistics

| Dimension | Mean | Empirical Std | Theoretical Std | Std Error | Skewness | Excess Kurtosis | KS Statistic | Coordinates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | 2.751e-04 | 0.088388 | 0.088388 | 4.247e-07 | -0.0034 | -0.0439 | 0.0034 | 128000 |
| 256 | -1.757e-04 | 0.062500 | 0.062500 | 2.496e-07 | -0.0065 | -0.0295 | 0.0023 | 256000 |
| 512 | 8.120e-06 | 0.044194 | 0.044194 | 0.000e+00 | -0.0065 | -0.0175 | 0.0020 | 512000 |
| 768 | -1.287e-05 | 0.036084 | 0.036084 | 0.000e+00 | 0.0052 | -0.0098 | 0.0009 | 768000 |
| 1024 | 1.043e-05 | 0.031250 | 0.031250 | 1.863e-09 | -0.0001 | -0.0141 | 0.0006 | 1024000 |
| 1536 | -2.646e-05 | 0.025516 | 0.025516 | 1.304e-08 | 0.0003 | -0.0039 | 0.0008 | 1536000 |
| 3072 | 1.836e-05 | 0.018042 | 0.018042 | 7.451e-09 | -0.0018 | -0.0029 | 0.0008 | 3072000 |

## 3. Figures

### Rotated coordinate histograms

![Rotated coordinate histograms](figures/figure_01_histogram_gaussian_overlay.png)

**Interpretation:** The empirical histograms closely follow the theoretical Gaussian density $N(0, 1/d)$. The distribution is centered near zero at every dimension, and the width shrinks with the expected $1/\sqrt d$ scaling.

### Dimension vs skewness

![Dimension vs skewness](figures/figure_02_dimension_vs_skewness.png)

**Interpretation:** Skewness remains close to zero across all dimensions. This indicates that the rotated coordinate distribution is symmetric and does not show meaningful directional bias.

### Dimension vs excess kurtosis

![Dimension vs excess kurtosis](figures/figure_03_dimension_vs_excess_kurtosis.png)

**Interpretation:** Excess kurtosis moves toward zero as dimension increases. The tails become increasingly Gaussian-like, which strengthens the source model used by the quantizer.

### Empirical vs theoretical standard deviation

![Empirical vs theoretical standard deviation](figures/figure_04_empirical_vs_theoretical_std.png)

**Interpretation:** The empirical standard deviation is visually indistinguishable from the theoretical $1/\sqrt d$ curve. This is the core validation of the concentration-of-measure prediction.

### QQ plot against Gaussian distribution

![QQ plot](figures/figure_05_qq_plot_gaussian.png)

**Interpretation:** The QQ plots lie close to the diagonal, with only small finite-sample deviations in the tails. This supports the claim that the Gaussian approximation is adequate for scalar quantizer design.

## 4. Analysis

The experiment directly validates the Gaussian source assumption behind TurboQuant Minimal. For normalized vectors on the high-dimensional sphere, random rotation produces coordinate marginals with variance $1/d$. The empirical results match this prediction across the full tested range.

The higher-order moments also support the approximation. Skewness remains near zero at every dimension, and excess kurtosis decreases in magnitude as dimension grows. This means the coordinate distribution becomes more Gaussian-like at higher dimensions.

The formal normality tests should be interpreted carefully. With hundreds of thousands to millions of coordinates per dimension, p-values can react to tiny deviations that are not practically important. The relevant evidence is the small effect size: near-zero skewness, near-zero excess kurtosis, small KS statistics, and exact standard deviation scaling.

## 5. Key Findings

- The empirical standard deviation follows $1/\sqrt d$ across all tested dimensions.
- Rotated coordinates remain centered near zero.
- Skewness stays near zero, indicating a symmetric coordinate distribution.
- Excess kurtosis approaches zero as dimension increases.
- QQ plots and KS statistics support the Gaussian approximation.
- The result validates the dimension-scaled source model used by TurboQuant Minimal.

## 6. Relationship to Quantizer Design

The five figures support one coherent design argument. The histogram and QQ plots establish the shape of the marginal distribution; the standard-deviation plot establishes its dimension-dependent scale; and the skewness and kurtosis plots show that the remaining departures from Gaussianity shrink rather than grow with dimension. Together, these results justify both parts of the quantizer prior: a symmetric source model and a range proportional to $1/\sqrt d$.

The experiment does not imply that uniform reconstruction levels are optimal. A Gaussian source concentrates probability near zero, so equal-width bins still allocate too much resolution to low-probability tails. That distinction explains the Phase 4 result: the Gaussian model is accurate, and Lloyd-Max benefits from that accuracy by moving reconstruction levels toward the high-density region.

## 7. Limitations

- The input vectors are normalized Gaussian samples, which are rotationally invariant before the explicit rotation. This experiment validates the spherical coordinate law, not the benefit of rotation for structured data.
- Coordinates from the same normalized vector are not statistically independent even when their marginal distributions are close to Gaussian.
- Millions of aggregated coordinates make formal hypothesis tests sensitive to negligible deviations; effect sizes and graphical agreement are more informative than p-values alone.
- Only one random seed and synthetic source family are used. Real embeddings may exhibit anisotropy, correlated subspaces, heavier tails, or non-unit norms.
- The analysis validates a scalar marginal model and does not by itself establish reconstruction quality or nearest-neighbor recall.

## 8. Conclusion

Phase 5 Gaussianity Analysis confirms the central statistical assumption behind the current TurboQuant Minimal pipeline. Random rotation of normalized high-dimensional vectors produces coordinates that are well modeled by $N(0, 1/d)$ for scalar quantizer design.

This validates the use of a dimension-scaled quantization range and provides a stronger foundation for the previous dimension scaling and quantizer comparison phases. The remaining question is how much reconstruction quality the rotation step contributes when the original vectors are structured.

*Generated from the Phase 5 Gaussianity Analysis on 2026-06-23. All figures and statistics are reproducible via `uv run experiments/05_gaussianity_analysis.py`.*
