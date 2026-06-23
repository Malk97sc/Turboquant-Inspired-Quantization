# Phase 5: Gaussianity Analysis

## Introduction

TurboQuant relies on a statistical source model: after normalization and random
orthogonal rotation, the coordinates of a high-dimensional vector should behave
approximately like independent samples from a Gaussian distribution with mean
zero and variance $1/d$.

Phase 3 already checked the dimension scaling behavior during quantization.
This phase isolates the statistical question directly. It removes reconstruction
quality from the primary experiment and asks whether the rotated coordinates
match the assumed scalar source distribution:

$$
X_i \approx N(0, 1/d)
$$

This experiment does not introduce TurboQuant-specific optimizations, TQ+, norm
correction, or learned quantizers. It focuses only on validating the distribution
seen by the scalar quantizer.

## Theoretical Background

### Concentration of Measure

For a random vector uniformly distributed on the unit sphere $S^{d-1}$, any
fixed coordinate projection has mean zero and variance $1/d$. As $d$ grows, the
marginal coordinate distribution becomes increasingly close to a Gaussian with
that variance. This is the concentration-of-measure argument used throughout the
TurboQuant experiments.

### Random Rotation

An orthogonal matrix $R$ preserves the norm of a vector:

$$
\|xR\|_2 = \|x\|_2
$$

When $x$ is normalized, the rotated vector remains on the unit sphere. If the
rotation is random, structured coordinate mass is spread across dimensions. For
Gaussian normalized vectors, the distribution is already rotationally invariant,
so the experiment primarily measures the finite-dimensional coordinate law.

### Gaussian Source Model

The scalar quantizer used in TurboQuant Minimal is parameterized by the standard
deviation $1/\sqrt{d}$. If rotated coordinates follow $N(0, 1/d)$, then the
range $[-4/\sqrt{d}, 4/\sqrt{d}]$ captures nearly all mass under the Gaussian
model. This makes the Gaussianity assumption directly relevant to quantizer
range selection.

### Higher-Order Moments

A true Gaussian distribution has skewness $0$ and excess kurtosis $0$. Skewness
measures asymmetry, while excess kurtosis measures tail heaviness relative to a
Gaussian. If the Gaussian approximation improves with dimension, both quantities
should remain close to zero and become more stable as $d$ increases.

### Statistical Tests

The experiment reports D'Agostino-Pearson normality tests and Kolmogorov-Smirnov
tests against $N(0, 1/d)$. These tests are useful diagnostics, but their p-values
can become overly sensitive when millions of coordinates are aggregated. The
primary evidence is therefore the combination of moment estimates, standard
deviation scaling, histograms, and QQ plots.

## Experimental Setup

### Parameters

- Dimensions: 128, 256, 512, 768, 1024, 1536, 3072
- Vectors per dimension: 1000
- Rotation seed: 42
- Source distribution: normalized Gaussian vectors
- Reference distribution: $N(0, 1/d)$

### Protocol

For each dimension:

1. Generate random vectors $x \sim N(0, I_d)$.
2. Normalize each vector to unit length.
3. Apply a fixed random orthogonal rotation.
4. Aggregate all rotated coordinates into a single sample.
5. Compare the empirical distribution against $N(0, 1/d)$.
6. Save summary statistics, formal tests, and figures.

### Metrics

Distribution moments:

- Mean
- Standard deviation
- Theoretical standard deviation $1/\sqrt{d}$
- Absolute standard deviation error
- Skewness
- Excess kurtosis

Statistical tests:

- D'Agostino-Pearson normality test
- Kolmogorov-Smirnov test against $N(0, 1/d)$

### Figures

- Figure 01: Rotated coordinate histogram with Gaussian overlay
- Figure 02: Dimension vs skewness
- Figure 03: Dimension vs excess kurtosis
- Figure 04: Empirical standard deviation vs theoretical standard deviation
- Figure 05: QQ plot against $N(0, 1/d)$

### Outputs

The experiment writes:

```text
results/
  turboquant_minimal/
    phase_05_gaussianity_analysis/
      detailed_results.json
      statistics_summary.json
      conclusion.md
      figures/
```

## Results

### Summary Table

| Dimension | Mean | Empirical Std | Theoretical Std | Skewness | Excess Kurtosis | KS Statistic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | 2.751e-04 | 0.088388 | 0.088388 | -0.0034 | -0.0439 | 0.0034 |
| 256 | -1.757e-04 | 0.062500 | 0.062500 | -0.0065 | -0.0295 | 0.0023 |
| 512 | 8.120e-06 | 0.044194 | 0.044194 | -0.0065 | -0.0175 | 0.0020 |
| 768 | -1.287e-05 | 0.036084 | 0.036084 | 0.0052 | -0.0098 | 0.0009 |
| 1024 | 1.043e-05 | 0.031250 | 0.031250 | -0.0001 | -0.0141 | 0.0006 |
| 1536 | -2.646e-05 | 0.025516 | 0.025516 | 0.0003 | -0.0039 | 0.0008 |
| 3072 | 1.836e-05 | 0.018042 | 0.018042 | -0.0018 | -0.0029 | 0.0008 |

### Key Observations from the Data

**The empirical standard deviation matches $1/\sqrt{d}$.** Across all tested
dimensions, the empirical and theoretical standard deviations agree to the
displayed precision.

**The mean remains close to zero.** The largest absolute mean is
$2.751 \times 10^{-4}$ at $d=128$, and all higher dimensions remain similarly
centered.

**Skewness remains near zero.** Skewness ranges from -0.0065 to 0.0052, which
indicates no meaningful asymmetry in the aggregated rotated coordinates.

**Excess kurtosis approaches zero.** Excess kurtosis moves from -0.0439 at
$d=128$ to -0.0029 at $d=3072$, consistent with increasingly Gaussian tails.

**The KS statistic is small.** The largest KS statistic is 0.0034 at $d=128$,
and it decreases at higher dimensions.

## Analysis

### Standard Deviation Scaling

The most important validation is the standard deviation scaling law. The
empirical standard deviation follows $1/\sqrt{d}$ across the entire tested
range. This supports the use of dimension-scaled quantizer ranges in TurboQuant
Minimal.

### Moment Convergence

The first four moments are consistent with the Gaussian source model. The mean
is centered, the variance matches the theoretical prediction, skewness remains
near zero, and excess kurtosis becomes closer to zero as dimension increases.

### Interpretation of Statistical Tests

The normality and KS tests are included as diagnostics, but the aggregated
sample sizes are very large. In this regime, p-values can flag tiny deviations
that have little practical relevance for quantization. The effect sizes and QQ
plots are more useful for evaluating whether the Gaussian model is adequate.

### Limitation of Rotationally Invariant Inputs

Normalized Gaussian vectors are already rotationally invariant. That makes this
experiment appropriate for testing the coordinate law on the sphere, but it does
not measure how much rotation helps structured vectors. The separate rotation
ablation experiment addresses that question.

## Key Findings

- Rotated coordinates are centered near zero across all tested dimensions.
- The empirical standard deviation follows $1/\sqrt{d}$.
- Skewness remains close to zero.
- Excess kurtosis approaches zero as dimension increases.
- QQ plots and small KS statistics support the Gaussian approximation.
- The Gaussian source model is empirically adequate for the current scalar
  quantizer range.

## Conclusion

Phase 5 Gaussianity Analysis validates the core distributional assumption behind
TurboQuant Minimal. After normalization and random rotation, aggregated
coordinates follow the expected $N(0, 1/d)$ scaling with near-zero skewness and
excess kurtosis.

The result strengthens the theoretical justification for using
dimension-scaled quantizer ranges. It also clarifies the scope of the evidence:
this experiment validates the Gaussian coordinate model, while reconstruction
benefits from rotation must be evaluated through ablations on structured input
distributions.

*Generated from 1000 vectors per dimension on 2026-06-23. Reproducible via `uv run experiments/05_gaussianity_analysis.py`.*
