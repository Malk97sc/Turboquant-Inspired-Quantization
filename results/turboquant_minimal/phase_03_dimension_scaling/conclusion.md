# Phase 3 Dimension Scaling -- Conclusion

> **Archived legacy result:** reconstruction metrics in this run used floor assignment for uniform
> quantization. The corrected nearest-level runner writes to a separate `_nearest` directory.

- **Configuration:** 128, 256, 512, 768, 1024, 1536, 3072-dimensional normalized random vectors
- **Sample size:** 1000 vectors evaluated at each dimension
- **Bitwidth:** 4
- **Metrics:** cosine similarity, MSE, relative L2 error, code utilization, rotated coordinate mean/std, standard deviation error, skewness, kurtosis

## 1. Main Result

The Phase 3 study confirms that TurboQuant Minimal behaves consistently across dimension. Cosine similarity remains essentially constant at approximately 0.9557 across the full range from 128 to 3072 dimensions, while the empirical rotated-coordinate standard deviation follows the theoretical law $1/ \sqrt d$ with sub-1% relative error at every tested point. Higher-order moments also converge toward zero, and code utilization increases steadily with dimension.

## 2. Summary Statistics

| Dimension | Cosine Similarity | MSE | Relative L2 Error | Code Utilization | Rotated Std | Std Error | Skewness Mean | Kurtosis Mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | 0.955837 | 6.900439e-04 | 0.296894 | 0.655438 | 0.088058 | 3.302483e-04 | -0.003293 | -0.039135 |
| 256 | 0.955882 | 3.446732e-04 | 0.296894 | 0.709313 | 0.062383 | 1.167531e-04 | -0.006708 | -0.030075 |
| 512 | 0.955758 | 1.728200e-04 | 0.297391 | 0.762438 | 0.044152 | 4.261419e-05 | -0.006444 | -0.018218 |
| 768 | 0.955760 | 1.152073e-04 | 0.297404 | 0.793000 | 0.036062 | 2.236638e-05 | 0.005240 | -0.009818 |
| 1024 | 0.955731 | 8.646367e-05 | 0.297515 | 0.811500 | 0.031235 | 1.516079e-05 | -0.000084 | -0.013809 |
| 1536 | 0.955742 | 5.762764e-05 | 0.297491 | 0.843125 | 0.025507 | 8.534348e-06 | 0.000318 | -0.004097 |
| 3072 | 0.955698 | 2.884264e-05 | 0.297652 | 0.882313 | 0.018039 | 2.882442e-06 | -0.001751 | -0.002945 |

## 3. Figures

### Reconstruction stability

![Dimension vs Distortion](figures/figure_01_dimension_vs_distortion.png)

**Interpretation:** Cosine similarity is stable across dimensions, which indicates that reconstruction quality is dimension-invariant at fixed bitwidth. MSE decreases as dimension grows, but that decrease is mechanical rather than a sign of improved per-coordinate fidelity.

### Gaussian scaling

![Dimension vs Gaussianity](figures/figure_02_dimension_vs_gaussianity.png)

**Interpretation:** The empirical standard deviation tracks the theoretical 1/sqrt(d) curve extremely closely. This is the core validation of the concentration-of-measure argument used in the quantizer design.

### Code utilization

![Dimension vs Code Utilization](figures/figure_03_dimension_vs_utilization.png)

**Interpretation:** Code utilization improves monotonically with dimension, reflecting a better match between the rotated coordinate distribution and the uniform quantizer bins.

### Higher-order Gaussianity

![Higher-Order Gaussianity Moments](figures/figure_04_gaussianity_moments.png)

**Interpretation:** Skewness and excess kurtosis both drift toward zero as dimension increases. The distribution becomes more symmetric and more Gaussian-like at higher dimensions.

## 4. Analysis

Cosine similarity stays tightly clustered around 0.9557 to 0.9559 across all dimensions, so the end-to-end reconstruction quality is effectively stable.

The rotated standard deviation matches the theoretical scale 1/sqrt(d) with very small error. That means the random rotation step produces coordinate statistics that behave exactly as expected under the spherical Gaussian approximation.

Code utilization rises from 65.5% at d=128 to 88.2% at d=3072. The most plausible explanation is that higher dimensions produce a more regular, more Gaussian coordinate distribution, which fills the central quantizer bins more efficiently.

Skewness and kurtosis are already close to zero at low dimensions and move even closer to zero as dimension increases. That is consistent with the Gaussianity assumption becoming stronger in higher dimensions.

## 5. Key Findings

- The empirical standard deviation follows 1/sqrt(d) across the full tested range.
- Cosine similarity is dimension-invariant at fixed 4-bit quantization.
- Code utilization improves steadily with dimension.
- Skewness and kurtosis converge toward zero, supporting the Gaussian approximation.
- No dimension-specific tuning is needed for the tested setup.

## 6. Conclusion

Phase 3 confirms that TurboQuant Minimal scales cleanly with dimension. The random rotation step produces the expected Gaussian-like coordinate behavior, the quantizer remains stable, and reconstruction quality does not degrade as dimension increases. The strongest practical implication is that the 4-bit design is portable across the tested dimensional range without retuning.

*Generated from the Phase 3 dimension scaling experiment on 2026-06-13.*
