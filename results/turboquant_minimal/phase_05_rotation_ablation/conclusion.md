# Phase 5 Rotation Ablation -- Conclusion

> **Archived legacy result:** this run used floor assignment for uniform quantization. The corrected
> nearest-level runner writes to a separate `_nearest` directory.

- **Configuration:** normalized sparse vectors with uniform scalar quantization
- **Sample size:** 1000 vectors evaluated at each dimension and bitwidth
- **Dimensions:** 128, 256, 512, 768, 1024, 1536
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Methods:** no rotation, random rotation
- **Metrics:** cosine similarity, MSE, relative L2 error, code utilization, compression ratio

## 1. Main Result

The Phase 5 rotation ablation shows that random rotation materially improves reconstruction quality for structured sparse inputs. The improvement is clearest in cosine similarity, where rotation outperforms the no-rotation baseline at every tested bitwidth and dimension.

For MSE, the effect depends on bitwidth. At 2 bits, the quantization grid is so coarse that rotation improves direction but can increase coordinate-wise squared error. From 3 bits upward, rotation reduces MSE, and the reduction generally becomes larger as dimension increases.

## 2. Summary Statistics

### Reference Dimension: d = 1536

| Bits | No Rotation MSE | Rotation MSE | MSE Reduction | No Rotation Cosine | Rotation Cosine | No Rotation Rel L2 | Rotation Rel L2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1.351731e-03 | 1.513775e-03 | 0.89x | 0.333308 | 0.499434 | 1.440873 | 1.524754 |
| 3 | 4.160892e-04 | 2.834193e-04 | 1.47x | 0.619789 | 0.834943 | 0.799207 | 0.659754 |
| 4 | 2.514026e-04 | 6.178306e-05 | 4.07x | 0.815618 | 0.955715 | 0.620922 | 0.308037 |
| 5 | 2.162809e-04 | 1.446108e-05 | 14.96x | 0.887584 | 0.989084 | 0.575763 | 0.149027 |
| 6 | 2.081444e-04 | 3.499240e-06 | 59.48x | 0.907185 | 0.997325 | 0.564782 | 0.073308 |
| 8 | 2.057036e-04 | 2.169701e-07 | 948.07x | 0.913313 | 0.999834 | 0.561447 | 0.018238 |

### 4-Bit Dimension Trend

| Dimension | No Rotation MSE | Rotation MSE | MSE Reduction | No Rotation Cosine | Rotation Cosine |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128 | 1.187406e-03 | 7.408277e-04 | 1.60x | 0.925211 | 0.956060 |
| 256 | 8.039772e-04 | 3.715622e-04 | 2.16x | 0.900424 | 0.955653 |
| 512 | 5.283639e-04 | 1.850707e-04 | 2.85x | 0.870869 | 0.955822 |
| 768 | 4.066044e-04 | 1.235126e-04 | 3.29x | 0.851517 | 0.955769 |
| 1024 | 3.370524e-04 | 9.240206e-05 | 3.65x | 0.835922 | 0.955850 |
| 1536 | 2.514026e-04 | 6.178306e-05 | 4.07x | 0.815618 | 0.955715 |

## 3. Figures

### Bitwidth vs MSE

![Bitwidth vs MSE](figures/figure_01_bitwidth_vs_mse.png)

**Interpretation:** Rotation reduces MSE from 3 bits upward. The 2-bit setting is an exception because the quantizer has only four levels, making the grid too coarse to preserve both coordinate-wise squared error and direction.

### Bitwidth vs cosine similarity

![Bitwidth vs cosine similarity](figures/figure_02_bitwidth_vs_cosine_similarity.png)

**Interpretation:** Rotation improves cosine similarity at every tested bitwidth and dimension. This indicates that rotation consistently improves directional reconstruction for sparse structured inputs.

### Bitwidth vs relative L2 error

![Bitwidth vs relative L2 error](figures/figure_03_bitwidth_vs_relative_l2_error.png)

**Interpretation:** Relative L2 error follows the same pattern as MSE. Rotation has a 2-bit tradeoff, then becomes clearly beneficial as bitwidth increases.

### Rate-distortion comparison

![Rate-distortion comparison](figures/figure_04_rate_distortion_comparison.png)

**Interpretation:** The rotation curve shifts downward relative to the no-rotation baseline from 3 bits upward. At the same compression ratio, rotation provides lower distortion once the bitwidth is high enough to represent the rotated source.

## 4. Analysis

The no-rotation baseline quantizes sparse coordinates directly. This is a poor match for the Gaussian-scaled uniform quantizer: most coordinates are zero, while a small number of active coordinates carry most of the norm. Direct scalar quantization therefore wastes many reconstruction levels near zero and clips or coarsely approximates active coordinates.

Random rotation spreads localized signal mass across all dimensions. After rotation, the coordinate distribution is closer to the Gaussian source model tested in the Gaussianity analysis. This makes the fixed dimension-scaled quantizer range more appropriate and improves reconstruction quality.

The largest practical improvements occur at moderate and high bitwidths. At d=1536, rotation reduces MSE by 4.07x at 4 bits, 14.96x at 5 bits, 59.48x at 6 bits, and 948.07x at 8 bits.

The 2-bit result is scientifically useful because it shows the limit of the mechanism. Rotation is not a universal MSE improvement independent of quantizer resolution. It improves angular quality even at 2 bits, but coordinate-wise MSE needs enough reconstruction levels to benefit from the Gaussianized representation.

## 5. Key Findings

- Rotation improves cosine similarity at every tested bitwidth and dimension.
- Rotation reduces MSE from 3 bits upward for structured sparse inputs.
- At 4 bits, the MSE reduction grows with dimension.
- The largest MSE reductions appear at higher bitwidths because the quantizer has enough resolution to exploit the rotated source.
- The 2-bit setting exposes a coarse-grid tradeoff: better direction, but worse MSE.

## 6. Metric Tradeoff and Practical Interpretation

The figures show why cosine similarity and MSE must be reported together. At 2 bits and d = 1536, rotation raises cosine similarity from 0.3333 to 0.4994, a large directional improvement, while MSE worsens from $1.35\times10^{-3}$ to $1.51\times10^{-3}$. The rotated reconstruction points in a better direction but has a less accurate coordinate-wise scale. From 3 bits onward, the quantizer has enough levels for both metrics to improve simultaneously.

The dimension trend is equally important. At 4 bits, the no-rotation cosine similarity deteriorates from 0.9252 at d = 128 to 0.8156 at d = 1536, whereas the rotated pipeline remains stable near 0.956. Rotation therefore removes a dimension-dependent failure mode of direct sparse quantization rather than providing only a fixed additive improvement.

Operationally, the result supports rotation whenever inputs may be sparse or strongly structured and the bitwidth is at least 3 in this setup. It does not support treating rotation as universally beneficial under every metric at extremely low precision.

## 7. Limitations

- The sparse vectors are synthetic and contain approximately $\sqrt d$ active coordinates. Other sparsity levels and heavy-tailed dense sources may move the crossover point.
- The quantizer range is fixed from the Gaussian source model. A separately calibrated no-rotation quantizer could reduce part of the measured gap, although it would sacrifice the training-free shared design.
- The experiment uses one random rotation seed and does not measure seed variance.
- Reconstruction metrics do not directly determine retrieval recall; downstream search is evaluated separately in Phase 8.
- Rotation cost is excluded, so the ablation quantifies quality contribution rather than end-to-end latency.

## 8. Conclusion

Phase 5 Rotation Ablation confirms that random rotation is a meaningful part of the TurboQuant Minimal reconstruction mechanism for structured inputs. The rotation step transforms a sparse, non-Gaussian coordinate distribution into a representation that is better matched to the scalar quantizer.

The answer to the ablation question is nuanced. Rotation consistently improves directional reconstruction, and it improves MSE once the bitwidth is at least 3 bits in this experiment. The benefit generally increases with dimension, especially at the 4-bit operating point used in earlier phases.

*Generated from the Phase 5 rotation ablation on 2026-06-23. All figures and statistics are reproducible via `uv run experiments/06_rotation_ablation.py`.*
