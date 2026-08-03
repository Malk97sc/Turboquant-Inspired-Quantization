# Phase 5 Codebook Utilization Study -- Conclusion

> **Archived legacy result:** this run used floor assignment for uniform quantization. The corrected
> nearest-level runner writes to a separate `_nearest` directory.

- **Configuration:** 1536-dimensional normalized vectors
- **Sample size:** 1000 vectors per source and method
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Sources:** Gaussian and sparse
- **Methods:** no rotation and random rotation
- **Metrics:** entropy, effective codes, occupancy, per-vector utilization, and quantization efficiency

## 1. Main Result

Random rotation is distributionally neutral for the Gaussian source and decisive for the sparse source. The Gaussian curves with and without rotation overlap at every bitwidth, as expected from rotational invariance. For sparse vectors, rotation transforms a nearly collapsed code distribution into one that aligns with the rotated Gaussian baseline to the displayed precision.

At 4 bits, rotation raises sparse-source entropy from 0.243 to 2.971 bits, a 12.23x increase. The corresponding effective code count rises from 1.18 to 7.84, a 6.62x gain without changing bitrate.

## 2. Four-Bit Summary

| Source | Method | Entropy (bits) | Mean Unique Codes | Mean Utilization | Effective Codes | Effective Utilization | Quantization Efficiency |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gaussian | No rotation | 2.971 | 13.49 | 0.843 | 7.84 | 0.490 | 0.743 |
| Gaussian | Rotation | 2.971 | 13.49 | 0.843 | 7.84 | 0.490 | 0.743 |
| Sparse | No rotation | 0.243 | 12.35 | 0.772 | 1.18 | 0.074 | 0.061 |
| Sparse | Rotation | 2.971 | 13.46 | 0.842 | 7.84 | 0.490 | 0.743 |

## 3. Figure Analysis

### Code entropy

![Code entropy](figures/figure_01_code_entropy.png)

The Gaussian and rotated-sparse curves overlap almost exactly. Their entropy grows approximately one bit whenever the nominal bitwidth grows by one, but remains about one bit below the theoretical maximum because a Gaussian source does not populate uniform-width bins equally. In contrast, unrotated sparse entropy stays between 0.180 and 0.303 bits over the entire 2--8 bit sweep. Adding nominal levels therefore provides almost no additional information unless the sparse source is rotated.

### Effective code utilization

![Effective utilization](figures/figure_02_effective_utilization.png)

Gaussian and rotated-sparse effective utilization remains near 46--51% across the sweep. Unrotated sparse utilization instead falls from 0.283 at 2 bits to 0.0048 at 8 bits. At 8 bits this source uses only 1.23 effective codes out of 256, whereas rotation raises the count to 131.70.

### Mean per-vector utilization

![Mean code utilization](figures/figure_03_mean_code_utilization.png)

This figure exposes why unique-code counts cannot be interpreted alone. At 2 bits, an unrotated sparse vector touches almost all four codes, yet its entropy is only 0.180 bits because the assignments are extremely imbalanced. At 4 bits it still touches 12.35 of 16 codes on average, but those assignments correspond to only 1.18 effective codes. Occupancy measures whether a code appears; entropy measures whether it carries a meaningful share of the representation.

### Quantization efficiency

![Quantization efficiency](figures/figure_04_quantization_efficiency.png)

For Gaussian and rotated sparse inputs, entropy per stored bit improves from roughly 0.43 at 2 bits to 0.88 at 8 bits. For unrotated sparse inputs it declines from 0.090 to 0.038. This is the clearest evidence that increasing bitwidth without first regularizing the source wastes most of the available code space.

## 4. Interpretation and Practical Implications

The experiment separates two concepts that are often conflated: code occupancy and information usage. A quantizer may observe many distinct codes while still encoding almost every coordinate with one dominant symbol. Entropy and effective-code metrics are therefore more reliable diagnostics than unique-code counts for structured sources.

Rotation does not make a Gaussian source uniformly distributed across bins; it makes a structured source resemble the Gaussian model for which the quantizer was designed. The remaining gap to maximum entropy is a property of Gaussian mass concentration and motivates the non-uniform Lloyd-Max and TurboQuant quantizers evaluated in later phases.

## 5. Limitations

- The experiment uses synthetic Gaussian and sparse sources at one reference dimension; real embedding distributions may have different tails and local structure.
- Entropy is measured over scalar code assignments and does not capture dependencies between coordinates or vectors.
- High entropy is not sufficient to guarantee low distortion or high retrieval recall; it must be interpreted alongside reconstruction metrics.
- The study uses one fixed rotation seed, so it establishes the mechanism but does not quantify seed-to-seed variance.

## 6. Key Findings

1. Gaussian code distributions are unchanged by rotation to the displayed precision.
2. Rotation increases 4-bit sparse entropy by more than 12x and effective code count by more than 6x.
3. Unique-code occupancy substantially overstates useful codebook usage for unrotated sparse vectors.
4. Additional bits are largely wasted on an unrotated sparse source, while the rotated source scales like the Gaussian baseline.
5. The results connect the rotation ablation to the later quantizer studies: rotation repairs source mismatch, and non-uniform quantization addresses the remaining Gaussian concentration.

## 7. Conclusion

Phase 5 confirms that random rotation is not merely changing which codes appear; it changes how information is distributed among them. For the sparse source, the transformation prevents code collapse and recovers the same entropy profile observed for Gaussian vectors. This explains why rotation improves reconstruction in the preceding ablation and why codebook quality should be evaluated with entropy-based metrics rather than occupancy alone.

*Generated on 2026-07-13T11:28:36.564328. Reproducible via `uv run experiments/07_codebook_utilization.py`.*
