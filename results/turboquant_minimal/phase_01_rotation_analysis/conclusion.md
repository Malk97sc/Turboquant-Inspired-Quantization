# TurboQuant Rotation Analysis -- Experimental Report

> **Archived legacy result:** this run used floor assignment for uniform quantization. The corrected
> nearest-level runner writes to a separate `_nearest` directory, so these values remain provenance
> artifacts rather than measurements of the current implementation.

- **Configuration:** 1536-dimensional vectors, 4-bit uniform quantization

- **Sample size:** 50 independent experiments (seeds 0-49)

- **Implementation:** TurboQuant Minimal (random rotation + uniform quantizer)

## 1. Single-Run Diagnostic

A single 512-dimensional run verifies correct end-to-end pipeline operation.

| Metric | Value |
|--------|-------|
| Cosine similarity | 0.9575 |
| MSE | 1.66e-04 |
| Unique codes (of 16) | 12 |

![Single-run diagnostic](figures/01_rotation_analysis_single.png)

**Figure 1:** 2x2 diagnostic panel for a single 512d run. Top-left: code value distribution across 4-bit quantization levels. Top-right: histogram of absolute reconstruction errors. Bottom-left: original vs reconstructed signal overlay (first 100 dimensions). Bottom-right: per-dimension absolute error scatter with mean error reference line.

## 2. Aggregate Experimental Results (n=50, 1536 dims)

### 2.1 Reconstruction Quality

![Reconstruction quality](figures/figure_01_reconstruction_quality.png)

**Figure 2:** Left: cosine similarity distribution across 50 runs (tight clustering around 0.956). Right: MSE distribution (highly concentrated around 5.74e-05).

| Statistic | Cosine Similarity | MSE |
|-----------|-------------------|-----|
| Mean | 0.955941 | 5.74e-05 |
| Std dev | 0.001137 | 1.48e-06 |
| Median | 0.955889 | 5.74e-05 |
| Min | 0.953031 | 5.40e-05 |
| Max | 0.958560 | 6.12e-05 |
| Q25 | 0.955153 | 5.65e-05 |
| Q75 | 0.956599 | 5.84e-05 |
| CV | 0.119% | 2.58% |

**Interpretation:** Cosine similarity exceeds 0.953 in every single run. The coefficient of variation (0.119%) is exceptionally low, confirming that reconstruction quality is insensitive to the random rotation seed. The MSE CV of 2.58% reflects a tightly bounded error distribution with no outliers.

### 2.2 Codebook Utilization

![Codebook utilization](figures/figure_02_code_utilization.png)

**Figure 3:** Left: unique codes per experiment (12-16 of 16 available). Right: code utilization ratio (unique / 2^n_bits), centered around 0.845.

| Unique Codes | Utilization (%) | Frequency |
|-------------|-----------------|-----------|
| 12 | 75.0 | 6 (12%) |
| 13 | 81.2 | 19 (38%) |
| 14 | 87.5 | 19 (38%) |
| 15 | 93.8 | 5 (10%) |
| 16 | 100.0 | 1 (2%) |

| Statistic | Value |
|-----------|-------|
| Mean unique codes | 13.52 |
| Std unique codes | 0.90 |
| Mean utilization | 0.845 (84.5%) |
| Std utilization | 0.056 |

**Interpretation:** The quantization scheme achieves 84.5% average codebook utilization without any training or adaptation. No experiment fell below 75% utilization, and one run achieved full 100% utilization. The distribution is symmetric around 13-14 codes, indicating that under-utilization is mild and driven by natural variance in random vector generation rather than systematic code collapse.

### 2.3 Quality vs Utilization

![Utilization vs quality](figures/figure_03_utilization_vs_quality.png)

**Figure 4:** Scatter plot of code utilization versus cosine similarity with linear trend line.

| Metric | Value |
|--------|-------|
| Pearson r | 0.0616 |
| p-value | 0.671 |

**Interpretation:** There is no statistically significant correlation between codebook utilization and reconstruction quality (p = 0.67). This is a positive finding: it means TurboQuant achieves consistent quality regardless of how many quantization levels happen to be populated in a given run. Quality is driven by the rotation-quantization mechanism, not by code coverage.

## 3. Compression Efficiency

| Metric | FP32 | 4-bit TurboQuant | Ratio |
|--------|------|------------------|-------|
| Bits per dimension | 32 | 4 | 8x |
| Storage per vector (1536d) | 49,152 bits (6,144 B) | 6,144 bits (768 B) | 8x |
| Cosine similarity | 1.0 (reference) | 0.9559 | 95.6% |
| Per-dimension error | 0 | ~0.0061 | -- |

The scheme delivers **8x compression** while preserving **95.6% cosine similarity**, with a per-dimension reconstruction error of approximately 0.0061 (derived from sqrt(MSE/1536)).

## 4. Statistical Robustness Assessment

| Robustness metric | Value | Threshold | Verdict |
|-------------------|-------|-----------|---------|
| Cosine CV | 0.119% | < 1% excellent | PASS |
| MSE CV | 2.58% | < 5% excellent | PASS |
| Min cosine (worst case) | 0.9530 | > 0.90 acceptable | PASS |
| Max MSE (worst case) | 6.12e-05 | < 1e-04 acceptable | PASS |
| IQR cosine spread | 0.0014 | < 0.01 narrow | PASS |
| IQR MSE spread | 1.88e-06 | < 5e-06 narrow | PASS |

All robustness metrics pass with substantial margins. The performance distribution is tight, symmetric, and free of pathological outliers.

## 5. Key Findings

1. **Direction preservation:** Cosine similarity of 0.956 +/- 0.001 across 50 independent random rotations confirms that the TurboQuant pipeline reliably preserves vector direction under aggressive 4-bit quantization.

2. **Seed insensitivity:** The 0.119% CV on cosine similarity demonstrates that the random rotation seed has negligible impact on reconstruction quality. This eliminates the need for rotation optimization or seed tuning.

3. **No quality-utilization trade-off:** Pearson r = 0.06 (p = 0.67) between code utilization and cosine similarity. Higher code coverage does not yield better reconstruction -- the mechanism is robust across the observed utilization range.

4. **Efficient codebook use:** 84.5% average utilization with zero runs below 75% indicates the uniform quantizer effectively covers the rotated coordinate space without systematic code waste.

5. **Training-free operation:** All results achieved with a fixed quantization grid (no Lloyd-Max optimization, no k-means, no per-vector adaptation). This makes TurboQuant suitable for online, streaming, and zero-shot scenarios.

## 6. Comparison: 512d vs 1536d

| Metric | 512d (single run) | 1536d (n=50 mean) |
|--------|-------------------|--------------------|
| Cosine similarity | 0.9575 | 0.9559 |
| MSE | 1.66e-04 | 5.74e-05 |
| Unique codes | 12 | 13.5 |
| Code utilization | 75.0% | 84.5% |
| Per-dim error | ~0.0180 | ~0.0061 |

Higher dimensionality (1536 vs 512) yields lower per-dimension reconstruction error (~3x improvement) and better codebook utilization (+9.5 pp), while maintaining equivalent cosine similarity. This is consistent with the Central Limit Theorem behavior: more dimensions produce better-distributed rotated coordinates, improving quantization efficiency.

## 7. Recommendations for Follow-up Research

1. **Bit-width sweep:** Characterize the quality-compression Pareto frontier across 2, 3, 4, 5, 6, 8 bits (experiment 02).
2. **Dimension scaling:** Quantify the relationship between vector dimensionality and reconstruction fidelity at fixed bit-width (experiment 03).
3. **Real embedding validation:** Replace random Gaussian vectors with actual text/image embeddings (e.g., OpenAI, Cohere, CLIP) to verify generalization.
4. **Recall impact:** Measure nearest-neighbor recall degradation in a retrieval benchmark (e.g., ANN-benchmarks with FAISS).
5. **Lloyd-Max comparison:** Implement the paper's learned quantization to quantify the gap between training-free and optimized quantization.

*Generated from 50 independent experiments on 2026-06-09. All figures and statistics are reproducible via `experiments/01_rotation_analysis.py`.*
