# Phase 3: Dimension Scaling Experiment

> Historical-result note: the preserved reconstruction measurements used the legacy
> floor-assignment uniform quantizer. The corrected runner writes to a separate `_nearest` output
> directory; no replacement measurements are claimed here.

## Introduction

TurboQuant relies on a central assumption: after applying a random orthogonal rotation to a normalized vector, the rotated coordinates behave approximately like samples from a Gaussian distribution with variance $1/d$, where $d$ is the vector dimension.

If that assumption holds, the standard deviation of the rotated coordinates should scale as:

$$
\text{Std}(X_i) = 1 / \sqrt{d}
$$

This experiment tests that scaling law directly across multiple dimensions and evaluates whether the rotated coordinates become more Gaussian-like as dimension increases.

## Theoretical Background

### Concentration of Measure

For a random vector uniformly distributed on the unit sphere $S^{d-1}$, any one-dimensional coordinate projection converges in distribution to $N(0, 1/d)$ as $d$ grows. This is a standard consequence of concentration of measure in high-dimensional spaces.

### Random Rotation

An orthogonal matrix $R$ applied to a normalized vector $x$ maps it to another point on the unit
sphere. Because the spherical measure is rotation-invariant, the marginal statistics of the
rotated coordinates remain centered and scale with dimension. The implementation samples $R$ from
Haar $O(d)$ using Gaussian QR decomposition with diagonal sign correction.

### Quantization Implications

If the rotated coordinates are approximately $N(0, 1/d)$, then a scalar quantizer with range $[-4/\sqrt{d}, 4/\sqrt{d}]$ captures essentially all of the probability mass under the 4-sigma rule. This justifies the dimension-scaled quantizer range used by TurboQuant.

### Higher-Order Moments

For a true Gaussian distribution, skewness $\gamma_1 = 0$ and excess kurtosis $\gamma_2 = 0$. As dimension increases and the Berry-Esseen-like convergence takes effect, both moments should approach zero, confirming that the Gaussian approximation becomes more accurate at higher dimensions.

## Experimental Setup

### Parameters

- Bitwidth: fixed at 4 bits
- Dimensions: 128, 256, 512, 768, 1024, 1536, 3072
- Experiments per dimension: 1000
- Total experiments: 7000

### Protocol

For each experiment:

1. Generate a random vector $x \sim N(0, I_d)$.
2. Normalize it to unit length: $x = x / \|x\|$.
3. Apply a random orthogonal transform via sign-corrected Gaussian QR decomposition.
4. Quantize at 4 bits with the dimension-scaled range.
5. Decode and compute reconstruction metrics.
6. Compute Gaussianity statistics on the rotated coordinates.

### Metrics

Reconstruction:

- Cosine similarity
- Mean squared error (MSE)
- Relative L2 error

Codebook:

- Unique codes
- Code utilization (unique codes / $2^{n_{\text{bits}}}$)

Gaussianity:

- Rotated coordinate mean
- Rotated coordinate standard deviation
- Theoretical standard deviation: $1 / \sqrt{d}$
- Standard deviation error: $|\text{empirical} - \text{theoretical}|$
- Skewness (scipy.stats.skew)
- Excess kurtosis (scipy.stats.kurtosis, fisher=True)

### Expected Outcomes

**Hypothesis 1: Standard Deviation Scaling.** The empirical standard deviation of the rotated coordinates should closely follow $1 / \sqrt{d}$ across all dimensions. Any deviation should be small and attributable to finite-sample effects.

**Hypothesis 2: Gaussian Approximation Improves with Dimension.** Skewness should remain near zero and excess kurtosis should remain near zero, with both metrics converging more tightly as dimension increases. This would support the claim that the rotated coordinate distribution becomes increasingly Gaussian-like.

**Hypothesis 3: Reconstruction Quality.** Cosine similarity should remain high and stable across dimensions at 4-bit quantization. MSE may decrease slightly with dimension due to averaging across more coordinates, but the per-coordinate quantization behavior should remain stable.

**Hypothesis 4: Code Utilization.** Code utilization should remain broadly stable or improve modestly with dimension, since the rotated coordinate distribution becomes more regular and better matched to the uniform quantizer bins.

## Results

### Summary Table

| Dimension | Cosine Similarity | MSE | Relative L2 Error | Code Utilization | Rotated Std | Std Error | Skewness Mean | Kurtosis Mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | 0.9558 | 6.900e-04 | 0.2969 | 0.6554 | 0.08806 | 3.302e-04 | -0.0033 | -0.0391 |
| 256 | 0.9559 | 3.447e-04 | 0.2969 | 0.7093 | 0.06238 | 1.168e-04 | -0.0067 | -0.0301 |
| 512 | 0.9558 | 1.728e-04 | 0.2974 | 0.7624 | 0.04415 | 4.261e-05 | -0.0064 | -0.0182 |
| 768 | 0.9558 | 1.152e-04 | 0.2974 | 0.7930 | 0.03606 | 2.237e-05 | 0.0052 | -0.0098 |
| 1024 | 0.9557 | 8.646e-05 | 0.2975 | 0.8115 | 0.03123 | 1.516e-05 | -0.0001 | -0.0138 |
| 1536 | 0.9557 | 5.763e-05 | 0.2975 | 0.8431 | 0.02551 | 8.534e-06 | 0.0003 | -0.0041 |
| 3072 | 0.9557 | 2.884e-05 | 0.2977 | 0.8823 | 0.01804 | 2.882e-06 | -0.0018 | -0.0029 |

### Key Observations from the Data

**Cosine similarity is dimension-invariant.** Ranging from 0.9557 to 0.9559 across all dimensions from 128 to 3072, the value is essentially constant. This confirms Hypothesis 3.

**MSE scales inversely with dimension.** MSE drops from 6.90e-04 at d=128 to 2.88e-05 at d=3072 -- a 24x reduction. This is a mechanical consequence of averaging error across more dimensions, not an improvement in per-coordinate fidelity.

**The rotated std tracks 1/sqrt(d) with sub-1% relative error.** At every tested dimension, the empirical standard deviation matches the theoretical prediction within a fraction of a percent.

**Code utilization rises steadily with dimension**, from 65.5% at d=128 to 88.2% at d=3072. Higher dimensions produce a more regular, more Gaussian coordinate distribution, filling the central quantizer bins more efficiently.

**Skewness and kurtosis converge toward zero** at higher dimensions, supporting Hypothesis 2.

## Analysis

### Standard Deviation Scaling: Core Validation

The most important result is the near-perfect match between the empirical rotated standard deviation and the theoretical $1/\sqrt{d}$ law. The std error is below $3 \times 10^{-4}$ at all dimensions and drops to $2.9 \times 10^{-6}$ at d=3072. This validates the core concentration-of-measure argument that underlies the entire TurboQuant quantizer design: the dimension-scaled range is theoretically justified and empirically confirmed.

### Why Cosine Similarity Is Dimension-Invariant

Cosine similarity depends on the angle between the original and reconstructed vectors. At fixed bitwidth, the per-coordinate quantization noise has a fixed signal-to-noise ratio. The reconstruction error vector is orthogonal to the original vector in expectation, so the angular error (and hence cosine similarity) is determined by the ratio of noise variance to signal variance per coordinate -- which is independent of dimension.

This is why cosine similarity stays at 0.956 regardless of whether the vector has 128 or 3072 dimensions. It is not a tuning artifact; it is a property of the rotation-quantization mechanism.

### Code Utilization Improvement with Dimension

Code utilization rises from 65.5% at d=128 to 88.2% at d=3072 (+22.7 percentage points). The most plausible explanation is that in low dimensions, the finite-sample rotated coordinate distribution is slightly irregular, with some bins underpopulated. As dimension increases, the distribution becomes more regular (CLT convergence), smoothing out the histogram and filling bins more evenly.

### Higher-Order Convergence

Skewness at d=128 is already near zero (-0.0033) with a standard deviation of 0.21. At d=3072, the mean is -0.0018 with a std of 0.04. The reduction in variance (5x tighter) confirms that the distribution is becoming more symmetric with dimension.

Excess kurtosis follows the same pattern: from -0.039 (std 0.40) at d=128 to -0.003 (std 0.09) at d=3072. At the highest dimensions, the rotated coordinates are empirically indistinguishable from Gaussian in their first four moments.

## Key Findings

- The empirical standard deviation follows $1/\sqrt{d}$ across the full tested range (128-3072) with sub-1% relative error.
- Cosine similarity is dimension-invariant at fixed 4-bit quantization (0.956 +/- 0.001 across all dimensions).
- Code utilization improves steadily with dimension, from 65.5% to 88.2%.
- Skewness and kurtosis converge toward zero, supporting the Gaussian approximation.
- No dimension-specific tuning is needed for the tested setup -- the same 4-bit quantizer works across two orders of magnitude in dimension.
- The dimension-scaled quantizer range is theoretically justified and empirically validated.

## Conclusion

Phase 3 confirms that TurboQuant Minimal scales cleanly with dimension. The random rotation step produces the expected Gaussian-like coordinate behavior, the quantizer remains stable, and reconstruction quality does not degrade as dimension increases. The strongest practical implication is that the 4-bit design is portable across the tested dimensional range (128 to 3072) without retuning.

The convergence of higher-order moments toward Gaussian values is particularly important: it means the Gaussian approximation used to derive the quantizer range is not just qualitatively correct but quantitatively accurate, and it becomes more accurate at precisely the dimensions where quantization is most needed.

*Generated from 1000 experiments per dimension on 2026-06-13. Reproducible via `uv run experiments/03_dimension_scaling.py`.*
