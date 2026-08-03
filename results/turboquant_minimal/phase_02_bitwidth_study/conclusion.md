# Phase 2 Bitwidth Study -- Conclusion

> **Archived legacy result:** this run used floor assignment for uniform quantization. The corrected
> nearest-level runner writes to a separate `_nearest` directory, so these values remain provenance
> artifacts rather than measurements of the current implementation.

- **Configuration:** 1536-dimensional normalized random vectors
- **Sample size:** 1000 vectors evaluated at each bitwidth
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Metrics:** cosine similarity, MSE, relative L2 error, code utilization, compression ratio

## 1. Main Result

The Phase 2 study shows a clean rate-distortion tradeoff under random rotation and uniform quantization. Quality improves monotonically with bitwidth, while distortion decreases approximately exponentially. The data are stable across runs, and the behavior is consistent with classical scalar quantization theory.

## 2. Summary Statistics

| Bitwidth | Cosine Similarity | MSE | Relative L2 Error | Code Utilization | Compression Ratio | Experiments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0.499539 +/- 0.017665 | 6.516424e-04 +/- 2.300194e-05 | 1.000305 +/- 0.017671 | 0.762000 +/- 0.053442 | 16.000000 | 1000 |
| 3 | 0.834688 +/- 0.005236 | 2.152503e-04 +/- 6.817215e-06 | 0.574928 +/- 0.009089 | 0.871750 +/- 0.043179 | 10.666667 | 1000 |
| 4 | 0.955742 +/- 0.001150 | 5.762764e-05 +/- 1.497704e-06 | 0.297491 +/- 0.003868 | 0.843125 +/- 0.052063 | 8.000000 | 1000 |
| 5 | 0.989080 +/- 0.000278 | 1.421892e-05 +/- 3.613419e-07 | 0.147773 +/- 0.001878 | 0.811875 +/- 0.038345 | 6.400000 | 1000 |
| 6 | 0.997326 +/- 0.000064 | 3.481321e-06 +/- 8.351460e-08 | 0.073120 +/- 0.000877 | 0.768000 +/- 0.026103 | 5.333333 | 1000 |
| 8 | 0.999834 +/- 0.000011 | 2.156743e-07 +/- 1.378670e-08 | 0.018193 +/- 0.000530 | 0.652203 +/- 0.012337 | 4.000000 | 1000 |

## 3. Figures

### Reconstruction and utilization trends

![Bitwidth trends](figures/figure_01_reconstruction_trends.png)

**Interpretation:** This figure condenses the core rate-distortion behavior of the study. Cosine similarity rises quickly as bitwidth increases, MSE falls on a log scale with an approximately linear trend, and relative L2 error decays steadily toward zero. The three panels show the same underlying conclusion from different angles: additional bits buy substantially better reconstruction quality, with the largest gains occurring at low precision.

### Quality versus utilization

![Quality vs utilization](figures/figure_02_quality_vs_utilization.png)

**Interpretation:** The left panel shows that direction preservation improves monotonically with bitwidth. The right panel shows code utilization peaking at low-to-mid precision and then declining as bitwidth increases. This is consistent with the rotated coordinates becoming more Gaussian-like, which concentrates probability mass in central bins and reduces occupancy of the outer code levels.

### Exponential distortion decay

![MSE decay](figures/figure_03_mse_decay.png)

**Interpretation:** The semilog plot makes the distortion law explicit. The near-linear trend on the log scale indicates exponential decay of MSE as bitwidth increases. This is the expected high-rate quantization regime and supports the interpretation that each extra bit yields a roughly multiplicative reduction in distortion.

### Compression ratio

![Compression ratio](figures/figure_04_compression_ratio.png)

**Interpretation:** Compression ratio decreases mechanically as bitwidth increases, because more bits are allocated per dimension. The plot frames the main engineering tradeoff in the study: low bitwidths deliver the strongest compression, while higher bitwidths retain more information at lower compression factors. The 5-bit and 6-bit settings occupy the middle ground between those extremes.

## 4. Analysis

Cosine similarity increases monotonically from 0.4995 at 2 bits to 0.9998 at 8 bits. The improvement is steep at low precision and saturates near 1 as bitwidth increases.

MSE decreases monotonically and approximately exponentially. The fitted decay on the log scale is consistent with the expected behavior of uniform quantization, where each additional bit reduces distortion by roughly a factor of four in the high-rate regime.

Relative L2 error follows the same trend as MSE, falling from approximately 1.0003 at 2 bits to 0.0182 at 8 bits. The variance is low across all settings, especially at higher bitwidths, which indicates stable reconstruction behavior over the shared dataset.

Code utilization declines at higher bitwidths because random rotation makes the coordinates more Gaussian-like and concentrates probability mass near zero. Under a uniform quantizer, the central bins receive most of the mass, while outer bins are used less frequently. This is expected and does not indicate failure of the quantizer.

## 5. Key Findings

- MSE decreases by approximately 4x for each additional bit.
- Cosine similarity approaches 1 rapidly beyond 5 bits.
- 5-bit quantization is a strong compromise between fidelity and compression.
- The results are consistent with classical quantization theory.

## 6. Conclusion

Phase 2 confirms that TurboQuant Minimal exhibits the expected rate-distortion behavior under random rotation and uniform quantization. Higher bitwidths systematically improve reconstruction quality, while distortion decays rapidly and utilization follows the concentration pattern predicted by the Gaussianized coordinates after rotation. The empirical evidence supports 5-bit quantization as a practical operating point for this setup.

*Generated from the Phase 2 bitwidth study on 2026-06-11T18:39:44.194398.*
