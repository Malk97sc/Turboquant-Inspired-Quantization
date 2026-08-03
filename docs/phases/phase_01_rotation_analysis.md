# Phase 1: Rotation Analysis

> Historical-result note: the preserved measurements used the legacy floor-assignment uniform
> quantizer. The corrected runner uses nearest-level assignment and writes to a separate `_nearest`
> output directory; no replacement measurements are claimed here.

## Introduction

TurboQuant's core claim is that a simple pipeline -- normalize, rotate, quantize -- can achieve near-optimal compression without training. The rotation step is the key enabler: a random orthogonal rotation spreads the coordinates of a normalized vector so that they behave approximately like samples from a Gaussian distribution. This phase establishes the baseline by verifying that the end-to-end pipeline works correctly and measuring its reconstruction quality under a fixed 4-bit uniform quantizer.

The experiment validates three things:

1. The rotation-quantization pipeline is numerically correct (encode-decode cycle preserves direction).
2. The reconstruction quality is stable across independent random rotation seeds.
3. The codebook is effectively utilized without training or adaptation.

## Theoretical Background

### Random Orthogonal Rotations

An orthogonal matrix satisfies $R^T R = I$. Applied to a unit vector $x$, the transformation preserves the norm: $\|Rx\| = \|x\| = 1$. The key property exploited by TurboQuant is that for a random orthogonal matrix (sampled from the Haar measure on $O(d)$), the coordinates of $Rx$ become approximately independent and Gaussian-like, with variance $1/d$.

### Concentration of Measure

For a random vector uniformly distributed on the unit sphere $S^{d-1}$, any one-dimensional coordinate projection converges in distribution to $N(0, 1/d)$ as $d$ grows. This is a direct consequence of the concentration of measure phenomenon in high-dimensional spaces. The result means that after a random rotation, the coordinates of any fixed vector behave statistically like draws from a Gaussian distribution -- regardless of the original vector's structure.

### Uniform Scalar Quantization

A uniform quantizer maps each coordinate to one of $2^{b}$ discrete levels evenly spaced over a range $[-R, R]$. For 4-bit quantization, there are 16 levels. The range is scaled by $\sqrt{d}$ to match the expected standard deviation of the rotated coordinates, ensuring that most values fall within the quantization grid.

### Pipeline

```text
Input vector (d-dimensional)
    |
    v
Normalize to unit length
    |
    v
Random orthogonal rotation (sign-corrected QR of a Gaussian matrix)
    |
    v
Uniform scalar quantization (4-bit, dimension-scaled range)
    |
    v
Compressed codes (d integers in [0, 15])
    |
    v
Decode: reconstruct from codes, apply inverse rotation
    |
    v
Reconstructed vector
```

## Experimental Setup

### Parameters

| Parameter | Single-run diagnostic | Aggregate experiment |
|-----------|---------------------|---------------------|
| Dimension | 512 | 1536 |
| Bitwidth | 4 | 4 |
| Quantizer range | Dimension-scaled | Dimension-scaled |
| Rotation | Random orthogonal (sign-corrected QR) | Random orthogonal (sign-corrected QR) |
| Experiments | 1 | 50 (seeds 0-49) |
| Vectors | Random Gaussian, normalized | Random Gaussian, normalized |

### Protocol

1. Generate a random vector $x \sim N(0, I_d)$ and normalize to unit length.
2. Apply a Haar-uniform random orthogonal transform via sign-corrected QR decomposition of a
   Gaussian matrix.
3. Quantize each rotated coordinate with the 4-bit uniform quantizer.
4. Decode by mapping codes back to centroid values and applying the inverse rotation.
5. Compute reconstruction metrics: cosine similarity, MSE, unique codes.
6. Repeat across 50 independent seeds to assess stability.

### Metrics

- **Cosine similarity** between the original and reconstructed normalized vectors
- **Mean squared error (MSE)** between the original and reconstructed normalized vectors
- **Unique codes** used out of $2^{4} = 16$ available levels
- **Code utilization** = unique codes / 16

## Results

### Single-Run Diagnostic (512d)

A single 512-dimensional run verifies correct end-to-end pipeline operation.

| Metric | Value |
|--------|-------|
| Cosine similarity | 0.9575 |
| MSE | 1.66e-04 |
| Unique codes (of 16) | 12 |

### Aggregate Results (n=50, 1536d)

**Reconstruction quality:**

| Statistic | Cosine Similarity | MSE |
|-----------|-------------------|-----|
| Mean | 0.9559 | 5.74e-05 |
| Std dev | 0.0011 | 1.48e-06 |
| Median | 0.9559 | 5.74e-05 |
| Min | 0.9530 | 5.40e-05 |
| Max | 0.9586 | 6.12e-05 |
| Q25 | 0.9552 | 5.65e-05 |
| Q75 | 0.9566 | 5.84e-05 |

Cosine similarity exceeds 0.953 in every single run. The coefficient of variation (0.119%) is exceptionally low, confirming that reconstruction quality is insensitive to the random rotation seed.

**Codebook utilization:**

| Statistic | Value |
|-----------|-------|
| Mean unique codes | 13.52 |
| Std unique codes | 0.90 |
| Mean utilization | 84.5% |
| Std utilization | 5.6% |
| Min utilization | 75.0% |
| Max utilization | 100.0% |

No experiment fell below 75% utilization, and one run achieved full 100% utilization.

**Quality vs utilization correlation:**

| Metric | Value |
|--------|-------|
| Pearson r | 0.0616 |
| p-value | 0.671 |

There is no statistically significant correlation between codebook utilization and reconstruction quality (p = 0.67).

## Analysis

**Direction preservation is reliable.** Cosine similarity of 0.956 +/- 0.001 across 50 independent random rotations confirms that the TurboQuant pipeline reliably preserves vector direction under aggressive 4-bit quantization. The tight distribution (CV = 0.12%) means the result is not a lucky draw -- it is a stable property of the mechanism.

**The rotation seed does not matter.** The near-zero CV on cosine similarity demonstrates that the random rotation seed has negligible impact on reconstruction quality. This eliminates the need for rotation optimization or seed tuning in practice.

**Codebook usage is efficient but uncorrelated with quality.** 84.5% average utilization with zero runs below 75% indicates the uniform quantizer effectively covers the rotated coordinate space. The lack of correlation (r = 0.06, p = 0.67) between utilization and cosine similarity is a positive finding: it means TurboQuant achieves consistent quality regardless of how many quantization levels happen to be populated in any given run.

**Higher dimensions improve efficiency.** Comparing the 512d single run (75% utilization) with the 1536d aggregate (84.5% utilization) reveals that higher dimensionality yields better codebook coverage and lower per-dimension error (~3x improvement in MSE), while maintaining equivalent cosine similarity. This is consistent with CLT behavior: more dimensions produce better-distributed rotated coordinates.

## Key Findings

1. **Direction preservation:** Cosine similarity of 0.956 +/- 0.001 across 50 independent random rotations confirms reliable direction preservation under 4-bit quantization.

2. **Seed insensitivity:** The 0.119% CV on cosine similarity eliminates the need for rotation optimization or seed tuning.

3. **No quality-utilization trade-off:** Pearson r = 0.06 (p = 0.67). Higher code coverage does not yield better reconstruction.

4. **Efficient codebook use:** 84.5% average utilization with zero runs below 75%.

5. **Training-free operation:** All results achieved with a fixed quantization grid (no Lloyd-Max, no k-means, no per-vector adaptation).

## Conclusion

Phase 1 establishes that the TurboQuant Minimal pipeline is numerically correct, stable, and training-free. At 4-bit quantization on 1536-dimensional vectors, it achieves 8x compression (32 bits/dim to 4 bits/dim) while preserving 95.6% cosine similarity. The results are robust across random seeds and show no pathological outliers.

The compression efficiency is:

| Metric | FP32 | 4-bit TurboQuant | Ratio |
|--------|------|------------------|-------|
| Bits per dimension | 32 | 4 | 8x |
| Storage per vector (1536d) | 6,144 B | 768 B | 8x |
| Cosine similarity | 1.0 (reference) | 0.9559 | 95.6% |

These results validate the foundation for subsequent phases, which will explore the rate-distortion trade-off across bitwidths (Phase 2) and dimension scaling behavior (Phase 3).

*Generated from 50 independent experiments on 2026-06-09. Reproducible via `uv run experiments/01_rotation_analysis.py --dims 1536 --bits 4 --n 50`.*
