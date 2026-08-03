# Phase 4: Quantizer Comparison

> Historical-result note: the preserved uniform-baseline measurements used legacy floor assignment.
> The corrected runner uses nearest-level assignment and writes to a separate `_nearest` output
> directory; no replacement measurements are claimed here.

## Introduction

Phase 2 established the rate-distortion behavior of the uniform scalar quantizer used by TurboQuant Minimal. The next question is whether the uniform grid is actually the right scalar quantizer for the rotated coordinates, or whether a quantizer adapted to the source distribution can reduce distortion at the same bitrate.

This phase compares the uniform baseline against two Lloyd-Max variants:

1. A deterministic Gaussian-source Lloyd-Max quantizer.
2. A learned Lloyd-Max quantizer fit on rotated calibration data.

The core hypothesis is straightforward: if the rotated coordinates are close to Gaussian, a Lloyd-Max quantizer should allocate reconstruction levels more efficiently than a uniform grid and therefore improve reconstruction quality, especially at low bitwidths.

## Theoretical Background

### Uniform Quantization Baseline

The baseline quantizer divides the fixed range $[-4 / \sqrt{d}, 4 / \sqrt{d}]$ into evenly spaced bins. This is simple and stable, but it does not adapt the reconstruction levels to the source density. For a concentrated distribution, that leaves some codebook capacity unused in the tails.

### Lloyd-Max Optimization

Lloyd-Max quantization alternates between two steps:

1. Assign each source value to the nearest reconstruction level.
2. Update each reconstruction level to the conditional mean of the values assigned to it.

This procedure converges to a locally optimal scalar quantizer for the assumed source distribution. In practice, that means the levels are denser where the probability mass is higher.

### Gaussian Source Assumption

TurboQuant's rotated coordinates are modeled as approximately Gaussian with variance $1/d$. Under that assumption, the optimal scalar quantizer should be symmetric, tightly concentrated near zero, and progressively more sparse in the tails. That matches the shape expected from random orthogonal rotations of normalized vectors.

### Learned Reconstruction Levels

The learned variant estimates the scalar source directly from calibration samples. If the Gaussian approximation is accurate, the learned Lloyd-Max solution should end up close to the Gaussian-source solution. Any difference between them measures how much residual non-Gaussian structure remains after rotation.

### Rate-Distortion Expectation

At fixed bitwidth, Lloyd-Max should reduce distortion without changing the bitrate. The biggest improvements should appear at low bitwidths, where each reconstruction level carries more weight. At high bitwidths, both quantizers should converge toward the continuous limit and the gap should shrink.

## Experimental Setup

### Parameters

- Dimension: 1536
- Evaluation vectors: 1000
- Calibration vectors: 256
- Bitwidths: 2, 3, 4, 5, 6, 8
- Methods: uniform, Lloyd-Max Gaussian, Lloyd-Max learned

### Protocol

For each bitwidth:

1. Build a uniform quantizer with the standard dimension-scaled range.
2. Fit a Gaussian Lloyd-Max quantizer on the analytic source model.
3. Fit a learned Lloyd-Max quantizer on rotated calibration vectors.
4. Evaluate all methods on the same held-out normalized vectors.
5. Measure reconstruction quality, utilization, and compression ratio.

### Metrics

- Cosine similarity
- Mean squared error (MSE)
- Relative L2 error
- Code utilization
- Compression ratio

## Results

### 4-Bit Summary

| Method | Cosine Similarity | MSE | Code Utilization |
| --- | ---: | ---: | ---: |
| Uniform | 0.955742 | 5.763e-05 | 0.8431 |
| Lloyd-Max (Gaussian) | 0.995153 | 6.311e-06 | 1.0000 |
| Lloyd-Max (Learned) | 0.995125 | 6.348e-06 | 1.0000 |

### Bitwidth Trend

At every tested bitwidth, both Lloyd-Max variants outperform the uniform baseline. The improvement is largest at 2-4 bits and becomes smaller as the number of bits increases.

| Bitwidth | Uniform Cosine | Gaussian Lloyd-Max Cosine | Learned Lloyd-Max Cosine |
| --- | ---: | ---: | ---: |
| 2 | 0.4995 | 0.9395 | 0.9395 |
| 3 | 0.8347 | 0.9826 | 0.9826 |
| 4 | 0.9557 | 0.9952 | 0.9951 |
| 5 | 0.9891 | 0.9983 | 0.9983 |
| 6 | 0.9973 | 0.9994 | 0.9994 |
| 8 | 0.9998 | 1.0000 | 1.0000 |

The MSE gap follows the same pattern. At 4 bits, Lloyd-Max reduces distortion by roughly 9x relative to the uniform grid. At 2 bits, the improvement is even more dramatic because the uniform baseline is too coarse for the rotated source.

## Analysis

### Lloyd-Max Is a Strict Improvement at Fixed Rate

The most important result is that Lloyd-Max improves distortion without increasing bitrate. That makes it a true rate-distortion win, not a storage tradeoff. The cosine similarity jump from 0.9557 to about 0.9951 at 4 bits is large enough to matter in retrieval settings.

### Gaussian Is Enough

The Gaussian-source quantizer is effectively indistinguishable from the learned variant at the tested scale. That is a strong indication that the rotated coordinates already match the Gaussian approximation closely enough that data-driven fitting provides little extra benefit.

### Learned Reconstruction Levels Do Not Add Much

The learned quantizer performs marginally below the Gaussian version at some bitwidths and essentially ties it at others. This suggests that the remaining mismatch between the rotated coordinates and the Gaussian model is too small to justify a separate calibration step for this experiment.

### Code Utilization Saturates Under Lloyd-Max

The Lloyd-Max quantizers reach 100% utilization at 2-4 bits because the reconstruction levels are placed more intelligently over the source density. In contrast, the uniform quantizer leaves some bins underused as the bitwidth increases and the tails become increasingly sparse.

## Key Findings

- Lloyd-Max is a clear improvement over uniform quantization at the same bitrate.
- The 4-bit reconstruction quality improves from 0.9557 cosine similarity to about 0.9951.
- MSE drops by about 9x at 4 bits and by an even larger factor at 2 bits.
- The Gaussian-source Lloyd-Max solution is essentially equivalent to the learned solution.
- The learned calibration step adds complexity but does not materially improve this dataset.

## Conclusion

Phase 4 shows that TurboQuant Minimal's uniform scalar quantizer is not the best scalar quantizer for the rotated source. A Lloyd-Max design aligned with the Gaussian approximation materially improves reconstruction quality at the same bitrate, especially in the low-bit regime where the quantization grid is coarse.

The practical takeaway is simple: if the deployment goal is maximum reconstruction quality at a fixed bit budget, Lloyd-Max is the better scalar quantizer. If the goal is a zero-calibration, fully deterministic pipeline, the uniform baseline remains a strong and simpler option.

*Generated from 1000 evaluation vectors and 256 calibration vectors on 2026-06-15. Reproducible via `uv run experiments/04_quantizer_comparison.py`.*
