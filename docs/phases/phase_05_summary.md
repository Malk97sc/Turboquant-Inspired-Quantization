# Phase 5: Gaussianity Analysis and Rotation Ablations

> Historical-result note: preserved rotation-ablation and code-utilization measurements used the
> legacy floor-assignment uniform quantizer. Corrected runners write to separate `_nearest` output
> directories; no replacement measurements are claimed here.

## Introduction

Phase 5 evaluates one of the central assumptions behind TurboQuant Minimal:
random rotations should transform normalized high-dimensional vectors into
coordinates that are well-modeled by a Gaussian distribution with variance
$1/d$.

This phase separates the statistical assumption from reconstruction quality.
The Gaussianity experiment measures whether rotated coordinates match
$N(0, 1/d)$. The rotation ablation measures whether the rotation step improves
quantization quality when the original coordinate distribution is structured.

This phase is intentionally research-oriented. It does not introduce TQ+,
norm correction, learned quantizers, or deployment-specific compression
optimizations.

## Theoretical Background

### Concentration of Measure

For a normalized random vector in high dimension, most one-dimensional
projections are small and approximately Gaussian. More precisely, coordinates of
points on the unit sphere $S^{d-1}$ have variance $1/d$, and their marginal
distribution approaches $N(0, 1/d)$ as dimension grows.

This is the statistical foundation for TurboQuant's dimension-scaled quantizer
range:

$$
[-4/\sqrt{d}, 4/\sqrt{d}]
$$

### Random Rotation

A random orthogonal rotation preserves Euclidean norm while changing the
coordinate representation of a vector. For structured inputs, such as sparse or
heavy-tailed vectors, rotation spreads localized mass across coordinates. This
can make a scalar quantizer behave as if it were operating on a more regular
source distribution.

### Gaussian Source Assumption

TurboQuant Minimal assumes that the rotated scalar coordinates are close enough
to $N(0, 1/d)$ that a fixed dimension-scaled quantizer range is appropriate.
If the assumption holds, no per-dataset range fitting is needed for the baseline
uniform quantizer.

### Rotation as an Ablation Variable

Rotation is not a compression operation by itself. It does not remove
information or change the norm. Its value comes from changing the coordinate
basis before scalar quantization. The ablation asks whether reconstruction
quality comes from quantization alone or from the rotation-quantization
combination.

### Low-Bit Quantization Behavior

At low bitwidths, the quantization grid is coarse. Rotation can improve angular
reconstruction by distributing signal across coordinates, but extremely low
bitwidths can still show MSE tradeoffs because the reconstruction levels are too
sparse to preserve both direction and coordinate-wise squared error.

## Experimental Setup

### Parameters

Gaussianity analysis:

- Dimensions: 128, 256, 512, 768, 1024, 1536, 3072
- Vectors per dimension: 1000
- Source distribution: normalized Gaussian vectors
- Reference distribution: $N(0, 1/d)$

Rotation ablation:

- Dimensions: 128, 256, 512, 768, 1024, 1536
- Bitwidths: 2, 3, 4, 5, 6, 8
- Vectors per dimension: 1000
- Default source distribution: normalized sparse vectors
- Methods: no rotation, random rotation

### Protocol

Gaussianity analysis:

1. Generate normalized Gaussian vectors.
2. Apply a random orthogonal rotation.
3. Aggregate rotated coordinates.
4. Compare the empirical distribution against $N(0, 1/d)$.
5. Save moment statistics, statistical tests, and plots.

Rotation ablation:

1. Generate normalized sparse vectors.
2. Quantize and dequantize directly for the no-rotation baseline.
3. Rotate, quantize, dequantize, and inverse rotate for the rotation method.
4. Evaluate both methods at each bitwidth and dimension.
5. Compare reconstruction quality and code utilization.

Codebook utilization:

1. Generate normalized Gaussian and sparse vectors at the reference dimension.
2. Measure code histograms for the uniform quantizer with and without rotation.
3. Compute entropy, effective utilization, and quantization efficiency.
4. Compare how source structure changes the distribution of codes.

### Metrics

Gaussianity metrics:

- Mean
- Standard deviation
- Skewness
- Excess kurtosis
- D'Agostino-Pearson normality test
- Kolmogorov-Smirnov test against $N(0, 1/d)$

Reconstruction metrics:

- Cosine similarity
- Mean squared error (MSE)
- Relative L2 error
- Code utilization
- Compression ratio

Code distribution metrics:

- Shannon entropy
- Mean unique codes
- Mean utilization
- Effective code utilization
- Quantization efficiency

### Outputs

The experiments write:

```text
results/
  turboquant_minimal/
    phase_05_gaussianity_analysis/
    phase_05_rotation_ablation/
    phase_05_codebook_utilization/
```

Each directory contains detailed JSON results, summary statistics, a conclusion
report, and publication-style figures.

## Results

### Gaussianity Summary

| Dimension | Mean | Empirical Std | Theoretical Std | Skewness | Excess Kurtosis |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128 | 2.751e-04 | 0.088388 | 0.088388 | -0.0034 | -0.0439 |
| 256 | -1.757e-04 | 0.062500 | 0.062500 | -0.0065 | -0.0295 |
| 512 | 8.120e-06 | 0.044194 | 0.044194 | -0.0065 | -0.0175 |
| 768 | -1.287e-05 | 0.036084 | 0.036084 | 0.0052 | -0.0098 |
| 1024 | 1.043e-05 | 0.031250 | 0.031250 | -0.0001 | -0.0141 |
| 1536 | -2.646e-05 | 0.025516 | 0.025516 | 0.0003 | -0.0039 |
| 3072 | 1.836e-05 | 0.018042 | 0.018042 | -0.0018 | -0.0029 |

### Rotation Ablation Summary at d = 1536

| Bitwidth | No Rotation MSE | Rotation MSE | MSE Reduction | No Rotation Cosine | Rotation Cosine |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 1.351731e-03 | 1.513775e-03 | 0.89x | 0.333308 | 0.499434 |
| 3 | 4.160892e-04 | 2.834193e-04 | 1.47x | 0.619789 | 0.834943 |
| 4 | 2.514026e-04 | 6.178306e-05 | 4.07x | 0.815618 | 0.955715 |
| 5 | 2.162809e-04 | 1.446108e-05 | 14.96x | 0.887584 | 0.989084 |
| 6 | 2.081444e-04 | 3.499240e-06 | 59.48x | 0.907185 | 0.997325 |
| 8 | 2.057036e-04 | 2.169701e-07 | 948.07x | 0.913313 | 0.999834 |

### Codebook Utilization Summary at d = 1536

| Source | Method | Entropy (bits) | Mean Unique Codes | Mean Utilization | Effective Utilization | Quantization Efficiency |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian | No rotation | 2.971 | 13.49 | 0.843 | 0.490 | 0.743 |
| Gaussian | Rotation | 2.971 | 13.49 | 0.843 | 0.490 | 0.743 |
| Sparse | No rotation | 0.243 | 12.35 | 0.772 | 0.074 | 0.061 |
| Sparse | Rotation | 2.971 | 13.46 | 0.842 | 0.490 | 0.743 |

### Key Observations from the Data

**Rotated coordinates match the expected scale.** Empirical standard deviation
matches $1/\sqrt{d}$ across all tested dimensions.

**Higher-order moments support Gaussianity.** Skewness remains near zero and
excess kurtosis moves closer to zero as dimension increases.

**Rotation improves angular reconstruction.** On the sparse source, cosine
similarity improves at every tested bitwidth and dimension.

**MSE improvement depends on bitwidth.** At 2 bits, MSE can be worse after
rotation because the scalar grid is extremely coarse. From 3 bits upward,
rotation reduces MSE in the default sparse experiment.

**The benefit increases with dimension.** At 4 bits, the MSE reduction grows
from 1.60x at $d=128$ to 4.07x at $d=1536$.

## Analysis

### Gaussianity Validation

The Gaussianity experiment confirms the most important part of the source model:
the empirical standard deviation follows $1/\sqrt{d}$. This supports the
dimension-scaled range used by the uniform quantizer.

The higher-order moments also support the approximation. The mean remains close
to zero, skewness is negligible, and excess kurtosis approaches zero at higher
dimensions. This indicates that the scalar source is well described by the
Gaussian model used in previous phases.

### Why Rotation Helps Structured Inputs

Sparse vectors have highly non-Gaussian coordinates before rotation. Many
coordinates are exactly zero, while a small number of active coordinates carry
most of the norm. Direct scalar quantization is poorly matched to that
distribution.

Random rotation spreads that concentrated mass across coordinates. After
rotation, the scalar distribution is closer to the Gaussian model, which makes
the fixed dimension-scaled quantizer range more appropriate.

### Low-Bit Tradeoff

The 2-bit case shows that rotation is not a universal MSE improvement under an
extremely coarse uniform quantizer. Rotation improves direction, as shown by
cosine similarity, but coordinate-wise squared error can increase when only four
reconstruction levels are available.

From 3 bits upward, the quantizer has enough resolution for the rotated
coordinate distribution to provide clear MSE improvements.

### Relationship to Previous Phases

Phase 3 showed that Gaussian-like behavior improves with dimension inside the
full codec pipeline. Phase 4 showed that a quantizer matched to the Gaussian
source can substantially improve rate-distortion behavior. Phase 5 strengthens
the foundation for both results by directly validating the source model,
separating rotation from quantization, and quantifying how code usage changes
as the source becomes structured or Gaussian-like.

## Limitations

The Gaussianity experiment uses normalized Gaussian vectors, which are already
rotationally invariant. This is appropriate for testing the spherical coordinate
law but does not represent every real embedding or activation distribution.

The ablation uses a synthetic sparse source to expose the role of rotation. It
is controlled and reproducible, but real datasets should be evaluated before
making deployment claims.

Formal normality-test p-values are not the primary decision criterion because
large aggregated coordinate counts make the tests sensitive to very small
deviations.

## Key Findings

- Rotated coordinates empirically follow the $N(0, 1/d)$ scaling law.
- Skewness stays near zero across all tested dimensions.
- Excess kurtosis approaches zero as dimension increases.
- Rotation improves cosine similarity for structured sparse vectors at every
  tested bitwidth.
- Rotation reduces MSE from 3 bits upward in the default sparse ablation.
- The MSE benefit from rotation generally increases with dimension.

## Conclusion

Phase 5 confirms that TurboQuant Minimal's random-rotation assumption is
statistically well supported. Rotated coordinates match the expected Gaussian
scale, higher-order moments are close to Gaussian values, structured-input
ablations show that rotation contributes meaningful reconstruction quality, and
the codebook utilization study shows that sparse inputs move toward balanced
code usage only after rotation.

The practical implication is that random rotation is not merely a cosmetic
preprocessing step. It is the operation that makes scalar quantization compatible
with high-dimensional structured vectors by moving the coordinate distribution
toward the Gaussian source model used by the quantizer.

*Generated from 1000 vectors per dimension on 2026-06-23. Reproducible via `uv run experiments/05_gaussianity_analysis.py` and `uv run experiments/06_rotation_ablation.py`.*
