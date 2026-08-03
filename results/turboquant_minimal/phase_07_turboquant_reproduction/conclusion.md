# Phase 7 TurboQuant Reproduction -- Conclusion

> **Archived legacy result:** the uniform baseline in this run used floor assignment. The corrected
> nearest-level runner writes to a separate `_nearest` directory; the optimized-quantizer artifacts
> remain preserved, but comparisons against uniform require a corrected rerun.

- **Dimensions:** 128, 256, 512, 768, 1024, 1536
- **Vectors per condition:** 1000
- **Calibration vectors per condition:** 256
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Sources:** normalized Gaussian and normalized sparse vectors
- **Methods:** uniform, Gaussian Lloyd-Max, TurboQuant, and TurboQuant+

## 1. Main Result

The paper-style quantizers reproduce the expected rate-distortion behavior and decisively outperform the uniform baseline, especially at low precision. Lloyd-Max and TurboQuant are nearly indistinguishable throughout the sweep, which shows that the exact spherical-coordinate density and its Gaussian approximation lead to almost the same scalar quantizer in the tested dimensions.

Across dimensions, TurboQuant reduces Gaussian-source MSE relative to uniform quantization by 19.95x at 2 bits, 10.09x at 4 bits, and 3.90x at 8 bits. The relative advantage narrows as resolution increases, but it remains measurable even when all methods approach unit cosine similarity.

## 2. Reference Summary at d = 1536, 4 Bits

| Source | Method | MSE | Cosine Similarity | Relative L2 | Reconstruction Norm | Norm Scale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian | Uniform | 6.173e-05 | 0.9557 | 0.3079 | 1.0464 | 1.0000 |
| Gaussian | Lloyd-Max | 6.220e-06 | 0.9952 | 0.0977 | 0.9962 | 1.0000 |
| Gaussian | TurboQuant | 6.219e-06 | 0.9952 | 0.0977 | 0.9962 | 1.0000 |
| Gaussian | TurboQuant+ | 6.219e-06 | 0.9952 | 0.0977 | 0.9950 | 0.9988 |
| Sparse | Uniform | 6.178e-05 | 0.9557 | 0.3080 | 1.0465 | 1.0000 |
| Sparse | Lloyd-Max | 6.199e-06 | 0.9952 | 0.0975 | 0.9965 | 1.0000 |
| Sparse | TurboQuant | 6.198e-06 | 0.9952 | 0.0975 | 0.9964 | 1.0000 |
| Sparse | TurboQuant+ | 6.197e-06 | 0.9952 | 0.0975 | 0.9953 | 0.9989 |

The table uses the actual per-dimension statistics for d = 1536; the figures below aggregate all tested dimensions.

## 3. Figure Analysis

### Reconstruction MSE

![Reconstruction MSE](figures/figure_01_mse.png)

On the logarithmic scale, all methods exhibit monotonic distortion decay as bitwidth increases. The three optimized curves overlap visually and stay well below uniform quantization. The gap is largest at 2 bits, where the uniform grid poorly allocates its four levels to the concentrated rotated source. Gaussian and sparse panels are also nearly identical, evidence that rotation has removed most of the original source-structure difference before scalar quantization.

### Cosine similarity

![Cosine similarity](figures/figure_02_cosine_similarity.png)

At 2 bits, aggregate cosine similarity rises from 0.4983 for uniform quantization to 0.9398 for TurboQuant. At 4 bits the values are 0.9558 and 0.9953. Above 5 bits the curves compress near 1.0, so MSE remains the more discriminating metric.

### MSE gain over uniform

![MSE gain](figures/figure_03_mse_gain.png)

The gain curve makes the diminishing relative advantage explicit: approximately 20x at 2 bits, 10.1x at 4 bits, and 3.9x at 8 bits for the Gaussian source. The Lloyd-Max, TurboQuant, and TurboQuant+ lines remain superimposed, so this experiment validates the paper-style family against uniform quantization but does not establish a meaningful winner within that family.

### Reconstruction norm

![Reconstruction norm](figures/figure_04_reconstruction_norm.png)

Uniform quantization strongly inflates norm at low precision: the aggregate mean is about 1.75 at 2 bits, 1.20 at 3 bits, and 1.05 at 4 bits. The optimized quantizers stay much closer to the unit-norm target, although they slightly undershoot at 2 bits. TurboQuant+ applies a fitted global scale close to one; it changes MSE and norm only marginally and cannot change cosine similarity because positive global scaling preserves direction.

## 4. TurboQuant+ Calibration Effect

At d = 1536 and 4 bits, the fitted scale is 0.9988 for Gaussian vectors and 0.9989 for sparse vectors. It reduces MSE relative to unscaled TurboQuant by only 0.009% and 0.015%, respectively. The correction is behaving as implemented, but its effect is a fine calibration rather than a second rate-distortion breakthrough.

## 5. Interpretation

The central reproduction result is agreement, not separation, between Lloyd-Max and TurboQuant. At these dimensions, the marginal distribution of a coordinate on the sphere is already close enough to Gaussian that both quantizer designs converge to nearly the same reconstruction levels. This is consistent with phases 3--5 and supports the implementation, but it does not demonstrate superiority of the exact spherical model.

## 6. Limitations

- Both sources are synthetic and normalized; real embeddings may contain norm variation, anisotropy, correlated dimensions, and heavier tails.
- The same fixed rotation family is used throughout, so rotation diversity is not part of the uncertainty estimate.
- TurboQuant+ fits one global scalar per condition. Per-vector or grouped norm correction could behave differently.
- The experiment evaluates reconstruction rather than retrieval; small MSE differences do not automatically imply measurable recall changes.
- Figure-level curves aggregate dimensions. Per-dimension tables must be used when making dimension-specific claims.

## 7. Key Findings

1. Paper-style quantization improves MSE by roughly 20x at 2 bits and 10x at 4 bits relative to the uniform baseline.
2. Lloyd-Max and TurboQuant are empirically equivalent in this controlled normalized setting.
3. Rotation makes Gaussian and sparse source results nearly identical after encoding.
4. Uniform quantization introduces substantial low-bit norm inflation that is largely absent from the optimized quantizers.
5. TurboQuant+ provides a small scale correction, not a meaningful cosine or rate-distortion gain in this experiment.

## 8. Conclusion

Phase 7 successfully reproduces the intended hierarchy: source-matched scalar quantizers materially outperform a uniform grid, while the exact TurboQuant density agrees with the Gaussian Lloyd-Max approximation in the high-dimensional regime. The evidence supports correctness of the paper-oriented codec and clarifies that the dominant gain comes from non-uniform level placement; calibrated norm correction is secondary.

*Generated on 2026-07-13T11:26:00.149615. Reproducible via `uv run experiments/09_turboquant_reproduction.py`.*
