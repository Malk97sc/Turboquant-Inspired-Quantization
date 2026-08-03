# Phase 4 Quantizer Comparison -- Conclusion

> **Archived legacy result:** the uniform baseline in this run used floor assignment. The corrected
> nearest-level runner writes to a separate `_nearest` directory; these values must not be used to
> characterize the current uniform quantizer.

- **Configuration:** 1536-dimensional normalized random vectors
- **Sample size:** 1000 evaluation vectors per bitwidth
- **Calibration set:** 256 normalized random vectors
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Methods:** uniform, Lloyd-Max Gaussian, Lloyd-Max learned

## 1. Main Result

The Phase 4 study shows that Lloyd-Max quantization is a clear improvement over the uniform scalar quantizer at the same bitrate. The gain is largest in the low-bit regime, where the reconstruction levels are coarse and adaptation to the source density matters most. At 4 bits, cosine similarity improves from 0.9557 for the uniform baseline to 0.9952 for the Gaussian Lloyd-Max quantizer, with the learned Lloyd-Max fit essentially tied at 0.9951.

## 2. Summary Statistics

| Bitwidth | Uniform Cosine | Gaussian Lloyd-Max Cosine | Learned Lloyd-Max Cosine | Uniform MSE | Gaussian Lloyd-Max MSE | Learned Lloyd-Max MSE | Uniform Utilization | Gaussian Utilization | Learned Utilization |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0.499539 | 0.939529 | 0.939522 | 6.516424e-04 | 7.873876e-05 | 7.874747e-05 | 0.762000 | 1.000000 | 1.000000 |
| 3 | 0.834688 | 0.982606 | 0.982605 | 2.152503e-04 | 2.264809e-05 | 2.265016e-05 | 0.871750 | 1.000000 | 1.000000 |
| 4 | 0.955742 | 0.995153 | 0.995125 | 5.762764e-05 | 6.311061e-06 | 6.348069e-06 | 0.843125 | 1.000000 | 1.000000 |
| 5 | 0.989080 | 0.998271 | 0.998259 | 1.421892e-05 | 2.251922e-06 | 2.267462e-06 | 0.811875 | 0.950969 | 0.942469 |
| 6 | 0.997326 | 0.999412 | 0.999405 | 3.481321e-06 | 7.652886e-07 | 7.748290e-07 | 0.768000 | 0.817859 | 0.787906 |
| 8 | 0.999834 | 0.999957 | 0.999957 | 2.156743e-07 | 5.578929e-08 | 5.574977e-08 | 0.652203 | 0.652012 | 0.652340 |

## 3. Figures

### Reconstruction Metrics

![Reconstruction metrics](figures/figure_01_reconstruction_metrics.png)

**Interpretation:** Lloyd-Max raises cosine similarity sharply at every tested bitwidth. The separation is strongest at 2-4 bits and narrows as the quantizer approaches the high-fidelity regime.

### Rate-Distortion Tradeoff

![Rate-distortion](figures/figure_02_rate_distortion.png)

**Interpretation:** The rate-distortion curve shifts downward for both Lloyd-Max variants relative to the uniform baseline. That means the same compression ratio now buys lower distortion.

### Code Utilization

![Code utilization](figures/figure_03_code_utilization.png)

**Interpretation:** The Gaussian and learned Lloyd-Max quantizers use all codes at 2-4 bits and remain highly utilized at higher bitwidths. The uniform baseline uses its codebook less efficiently as bitwidth increases.

### Reconstruction Levels

![Reconstruction levels](figures/figure_04_reconstruction_levels.png)

**Interpretation:** The Lloyd-Max reconstruction levels are concentrated near zero, which matches the Gaussian-like distribution produced by random rotation. The uniform baseline keeps evenly spaced levels regardless of density, which is why it leaves distortion on the table.

## 4. Analysis

The most important result is not just that Lloyd-Max improves cosine similarity, but that it does so without changing the bitrate. That makes it a genuine rate-distortion improvement rather than a storage tradeoff.

At 4 bits, the Gaussian Lloyd-Max quantizer reduces MSE from 5.76e-05 to 6.31e-06, which is roughly a 9x improvement. The learned Lloyd-Max fit is extremely close to the Gaussian fit and does not materially change the outcome. This suggests that the rotated coordinates are already well described by the Gaussian source assumption used in the theory.

The low-bit regime shows the largest benefit. At 2 bits, the uniform quantizer is still close to a coin-flip directional match, while the Lloyd-Max design already reaches cosine similarity above 0.939. That is a substantial practical difference if the compressed representation is used for retrieval or approximate search.

At 8 bits, the three methods converge. That is expected: once the quantizer is fine enough, the difference between uniform and optimized reconstruction levels becomes small.

## 5. Key Findings

- Lloyd-Max is a clear improvement over uniform quantization at the same bitrate.
- The 4-bit cosine similarity improves from 0.9557 to 0.9952 with the Gaussian Lloyd-Max design.
- The learned Lloyd-Max quantizer is effectively tied with the Gaussian-source solution.
- The biggest benefit appears at low bitwidths, where quantization levels are scarce.
- At high bitwidths, all methods converge toward near-lossless behavior.

## 6. Conclusion

Phase 4 shows that TurboQuant Minimal benefits materially from a better scalar quantizer. The Gaussian Lloyd-Max design matches the source model implied by the random-rotation analysis and delivers a strong distortion reduction without any increase in storage cost. The learned Lloyd-Max variant confirms the same conclusion empirically, but it does not outperform the analytic Gaussian assumption by a meaningful margin.

The practical takeaway is straightforward: if the goal is the best reconstruction quality at a fixed bitrate, Lloyd-Max is the better choice. If the goal is the simplest zero-calibration pipeline, the uniform quantizer remains acceptable, but it leaves measurable performance on the table.

*Generated from the Phase 4 quantizer comparison experiment on 2026-06-15. All figures and statistics are reproducible via `uv run experiments/04_quantizer_comparison.py`.*
