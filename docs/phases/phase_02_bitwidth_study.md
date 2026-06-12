# Phase 2 Bitwidth Study

## Introduction

Rate-distortion analysis is the central tool for evaluating lossy compression. It measures the tradeoff between representational cost and reconstruction quality, which is exactly the operating point studied in TurboQuant. For a fixed latent dimension, increasing bitwidth raises code rate and typically reduces distortion. The goal of this phase is to quantify that relationship empirically for normalized vectors under random rotation and uniform quantization.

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

## Key Findings

- MSE drops by approximately 4x for each additional bit.
- Cosine similarity approaches 1 rapidly beyond 4 bits.
- 5-bit quantization is a strong tradeoff point between compression and fidelity.
- The results are consistent with classical quantization theory.

## Conclusion

The Phase 2 study confirms that TurboQuant exhibits a clean rate-distortion tradeoff under random rotation and uniform quantization. Higher bitwidths improve reconstruction quality monotonically, while the distortion curve follows the expected exponential decay. The results support the use of low-bit quantization as a practical design point, with 5 bits emerging as a particularly balanced configuration for this setup.
