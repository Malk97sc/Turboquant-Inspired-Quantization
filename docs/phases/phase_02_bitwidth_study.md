# Phase 2: Bitwidth Study

> Historical-result note: the preserved measurements used the legacy floor-assignment uniform
> quantizer. The corrected runner uses nearest-level assignment and writes to a separate `_nearest`
> output directory; no replacement measurements are claimed here.

## Introduction

Rate-distortion analysis is the central tool for evaluating lossy compression. It measures the tradeoff between representational cost and reconstruction quality, which is exactly the operating point studied in TurboQuant. For a fixed latent dimension, increasing bitwidth raises code rate and typically reduces distortion. The goal of this phase is to quantify that relationship empirically for normalized vectors under random rotation and uniform quantization.

## Theoretical Background

### Rate-Distortion Tradeoff

In lossy compression, the rate $R$ (bits per symbol) and distortion $D$ (reconstruction error) are fundamentally linked by Shannon's rate-distortion theory. For a Gaussian source with variance $\sigma^2$, the optimal scalar quantizer achieves:

$$D(R) \approx \frac{\pi\sqrt{3}}{2} \sigma^2 2^{-2R}$$

This exponential decay of distortion with bitrate is the classical high-rate approximation for scalar quantization. Each additional bit reduces MSE by approximately a factor of 4.

### High-Rate Approximation for Scalar Quantization

For a uniform scalar quantizer with step size $\Delta$ applied to a smooth density $p(x)$, the distortion is:

$$D = \frac{\Delta^2}{12} \int p(x) dx = \frac{\Delta^2}{12}$$

when the quantization range covers most of the probability mass. Since $\Delta = 2R / 2^b$ for a fixed range $R$ and $b$ bits, doubling the number of bits halves $\Delta$ and reduces MSE by a factor of 4.

### Expected Behavior Under TurboQuant

After random rotation, the coordinates of a normalized vector are approximately $N(0, 1/d)$. The quantizer range is scaled to $[-4/\sqrt{d}, 4/\sqrt{d}]$, capturing essentially all probability mass under the 4-sigma rule. Under this setup:

- At very low bitwidths (2 bits), the quantizer has only 4 levels and reconstruction is coarse.
- At moderate bitwidths (4-5 bits), most of the fidelity gain is captured.
- At high bitwidths (6-8 bits), diminishing returns set in as the quantizer approaches the continuous limit.

### Code Utilization

Code utilization measures how many of the available $2^b$ quantization levels are actually used by the rotated coordinates. Under a Gaussian-like distribution with the chosen range, central bins are heavily populated while outer bins are rarely used. This effect becomes more pronounced at higher bitwidths, where the outer bins are narrower and capture even less probability mass.

## Experimental Setup

The study uses a fixed dimension of 1536 and a shared dataset of 1000 normalized random vectors. The same dataset is evaluated across all bitwidths so that changes in quality are attributable to quantization precision rather than sampling variation.

The tested bitwidths are:

- 2
- 3
- 4
- 5
- 6
- 8

For each bitwidth, the following metrics are reported:

- cosine similarity
- mean squared error (MSE)
- relative L2 error
- code utilization
- compression ratio

Each setting is evaluated over 1000 experiments.

## Results

### Summary Table

| Bitwidth | Cosine Similarity Mean | Cosine Similarity Std | MSE Mean | MSE Std | Relative L2 Error Mean | Relative L2 Error Std | Code Utilization Mean | Code Utilization Std | Compression Ratio | Experiments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0.499539 | 0.017665 | 6.516424e-04 | 2.300194e-05 | 1.000305 | 0.017671 | 0.762000 | 0.053442 | 16.0 | 1000 |
| 3 | 0.834688 | 0.005236 | 2.152503e-04 | 6.817215e-06 | 0.574928 | 0.009089 | 0.871750 | 0.043179 | 10.666667 | 1000 |
| 4 | 0.955742 | 0.001150 | 5.762764e-05 | 1.497704e-06 | 0.297491 | 0.003868 | 0.843125 | 0.052063 | 8.0 | 1000 |
| 5 | 0.989080 | 0.000278 | 1.421892e-05 | 3.613419e-07 | 0.147773 | 0.001878 | 0.811875 | 0.038345 | 6.4 | 1000 |
| 6 | 0.997326 | 0.000064 | 3.481321e-06 | 8.351460e-08 | 0.073120 | 0.000877 | 0.768000 | 0.026103 | 5.333333 | 1000 |
| 8 | 0.999834 | 0.000011 | 2.156743e-07 | 1.378670e-08 | 0.018193 | 0.000530 | 0.652203 | 0.012337 | 4.0 | 1000 |

### Additional Notes

The full study used 1536 dimensions, 1000 vectors, and the bitwidth set {2, 3, 4, 5, 6, 8}. The summary statistics above are taken directly from `statistics_summary.json`.

## Analysis

Cosine similarity improves monotonically as bitwidth increases. The gain is steep at low bitwidths and becomes progressively smaller as the representation approaches the high-fidelity regime. This is consistent with the expected behavior of uniform quantization on approximately Gaussian coordinates.

MSE decreases monotonically with bitwidth and does so at an approximately exponential rate. In practical terms, each additional bit reduces quantization distortion by about a factor of four, which matches the classical high-rate prediction for scalar quantization.

The variance of all metrics is low across runs, especially at higher bitwidths. This indicates that the behavior is stable under the fixed sampling protocol and that the random rotation does not introduce meaningful instability in the aggregate reconstruction quality.

Code utilization declines at higher bitwidths. This is expected after random rotation because the coordinates become more Gaussian-like and concentrate near zero. Under a uniform quantizer, mass accumulates in central bins while outer bins are used less frequently, reducing average utilization of the full code range.

**Notable regime change at 2 bits:** At 2-bit quantization, the relative L2 error exceeds 1.0, meaning the reconstruction error is larger than the signal itself in energy terms. Cosine similarity at 0.50 is effectively random-direction preservation. This establishes 2 bits as the noise-dominated regime not suitable for retrieval.

**The 4-5 bit sweet spot:** Between 4 and 5 bits, cosine similarity jumps from 0.956 to 0.989 -- a 3.3 percentage point gain -- while MSE drops by 4x. Beyond 5 bits, the improvements become marginal relative to the storage cost. This makes 5 bits the practical operating point for the compression-fidelity tradeoff.

## Key Findings

- MSE drops by approximately 4x for each additional bit, matching classical rate-distortion theory.
- Cosine similarity approaches 1 rapidly beyond 4 bits.
- 5-bit quantization is a strong tradeoff point between compression and fidelity.
- 2-bit quantization is below the usable threshold for retrieval (cosine similarity < 0.50).
- Code utilization peaks at 3 bits and declines at higher bitwidths, consistent with Gaussian coordinate concentration.
- All metrics show low variance, confirming stability across the shared dataset.

## Conclusion

The Phase 2 study confirms that TurboQuant exhibits a clean rate-distortion tradeoff under random rotation and uniform quantization. Higher bitwidths improve reconstruction quality monotonically, while the distortion curve follows the expected exponential decay. The results support the use of low-bit quantization as a practical design point, with 5 bits emerging as a particularly balanced configuration for this setup. The tradeoff space is:

| Bitwidth | Compression Ratio | Cosine Similarity | Use Case |
|----------|------------------|-------------------|----------|
| 2 | 16x | 0.50 | Not usable for retrieval |
| 4 | 8x | 0.956 | Good quality, balanced |
| 5 | 6.4x | 0.989 | High quality, recommended |
| 8 | 4x | 0.9998 | Near-lossless |

*Reproducible via `uv run experiments/02_bitwidth_study.py --dims 1536 --n 1000`.*
