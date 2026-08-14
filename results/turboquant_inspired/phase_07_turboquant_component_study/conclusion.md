# Phase 7 TurboQuant Component Study -- Conclusion

- **Dimensions:** 128, 256, 512, 768, 1024, 1536
- **Vectors per condition:** 1000
- **Calibration vectors per condition:** 256
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Sources:** normalized Gaussian and normalized sparse vectors
- **Methods:** uniform, Gaussian Lloyd-Max, TurboQuant, and Norm-Calibrated TurboQuant

## 1. Main Result

Norm-Calibrated TurboQuant is a repository-defined global-scale extension, not
a paper-defined TurboQuant variant.

Paper-style quantizers MSE reduction at 2 bits showed large improvement (4.4x), at 4 bits showed substantial improvement (1.5x), and at 8 bits remained stable relative to the uniform baseline. The relative advantage narrows as resolution increases but remains measurable at every tested bitrate.

Lloyd-Max and TurboQuant are indistinguishable at 4 bits (MSE values are indistinguishable (difference: 0.0006)). This indicates that the exact spherical-coordinate density and its Gaussian approximation lead to nearly identical scalar quantizers in the tested dimensions.

## 2. Reference Summary at d = 1536, 4 Bits

| Source | Method | MSE | Cosine Similarity | Relative L2 | Reconstruction Norm | Norm Scale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian | Uniform | 1.544e-05 | 0.9884 | 0.1540 | 1.0118 | 1.0000 |
| Gaussian | Lloyd-Max | 6.220e-06 | 0.9952 | 0.0977 | 0.9962 | 1.0000 |
| Gaussian | TurboQuant | 6.219e-06 | 0.9952 | 0.0977 | 0.9962 | 1.0000 |
| Gaussian | Norm-Calibrated TurboQuant | 6.219e-06 | 0.9952 | 0.0977 | 0.9950 | 0.9988 |
| Sparse | Uniform | 1.541e-05 | 0.9884 | 0.1538 | 1.0118 | 1.0000 |
| Sparse | Lloyd-Max | 6.199e-06 | 0.9952 | 0.0975 | 0.9965 | 1.0000 |
| Sparse | TurboQuant | 6.198e-06 | 0.9952 | 0.0975 | 0.9964 | 1.0000 |
| Sparse | Norm-Calibrated TurboQuant | 6.197e-06 | 0.9952 | 0.0975 | 0.9953 | 0.9989 |

The table uses the actual per-dimension statistics for d = 1536; the figures below aggregate all tested dimensions.

## 3. Figure Analysis

### Reconstruction MSE

![Reconstruction MSE](figures/figure_01_mse.png)

On the logarithmic scale, all methods exhibit monotonic distortion decay as bitwidth increases. The three paper-style curves are indistinguishable and remain well below uniform quantization. The gap is largest at 2 bits (3.23e-04 vs 1.76e-03). Gaussian and sparse panels produce nearly identical results after rotation.

### Cosine similarity

![Cosine similarity](figures/figure_02_cosine_similarity.png)

At 2 bits, aggregate cosine similarity rises from 0.8191 (uniform) to 0.9398 (TurboQuant). At 4 bits the values are 0.9884 and 0.9953. Above 5 bits the curves compress near 1.0, so MSE remains the more discriminating metric.

### MSE gain over uniform

![MSE gain](figures/figure_03_mse_gain.png)

The gain curve shows diminishing relative advantage: 0.2x at 2 bits, 0.4x at 4 bits, and 1.0x at 8 bits. The Lloyd-Max, TurboQuant, and Norm-Calibrated TurboQuant lines are indistinguishable.

### Reconstruction norm

![Reconstruction norm](figures/figure_04_reconstruction_norm.png)

Uniform quantization inflates reconstruction norm at low precision: mean 1.37 at 2 bits, 1.01 at 4 bits. The paper-style quantizers stay closer to the unit-norm target. Norm-Calibrated TurboQuant applies a fitted global scale from the calibration set; it changes MSE remained stable and cannot change cosine similarity because positive global scaling preserves direction.

## 4. Norm-Calibrated TurboQuant Effect

At d=1536 and 4 bits, the fitted scale is 0.9988 (Gaussian) and 0.9989 (sparse). The MSE change relative to unscaled TurboQuant is remained stable for Gaussian and remained stable for sparse sources. The correction is functioning as implemented but its effect is a fine calibration rather than a primary rate-distortion mechanism.

## 5. Interpretation

The central result is indistinguishable performance between Lloyd-Max and TurboQuant (MSE values are indistinguishable (difference: 0.0006)). At these dimensions, the marginal coordinate distribution on the sphere is already close enough to Gaussian that both quantizer designs converge to nearly the same reconstruction levels. This is consistent with results from Phases 3-5.

## 6. Limitations

- Both sources are synthetic and normalized; real embeddings may differ.
- The same fixed rotation seed is used throughout.
- Norm-Calibrated TurboQuant fits one global scalar; per-vector correction may differ.
- Evaluates reconstruction, not retrieval.
- Figure curves aggregate dimensions.

## 7. Key Findings

1. Paper-style quantization large improvement (4.4x) in MSE at 2 bits, substantial improvement (1.5x) at 4 bits (MSE reduced 5.4x and 2.5x)
2. Lloyd-Max and TurboQuant are indistinguishable (MSE values are indistinguishable (difference: 0.0006))
3. Rotation makes Gaussian and sparse source results nearly identical
4. Uniform quantization inflates reconstruction norm (1.37 at 2 bits, 1.01 at 4 bits)
5. Norm-Calibrated TurboQuant provides a negligible MSE change (remained stable)

## 8. Conclusion

The experiment reproduces the expected hierarchy: source-matched scalar quantizers achieve large to negligible MSE reductions over uniform quantization, while Lloyd-Max and TurboQuant produce indistinguishable results. The dominant gain comes from non-uniform level placement (substantial improvement (1.5x)); calibrated norm correction contributes a negligible additional MSE change.


*Generated on 2026-08-13T10:30:55.304421. Reproducible via `uv run experiments/09_turboquant_reproduction.py`.*
