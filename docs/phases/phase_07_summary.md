# Phase 7: TurboQuant Reproduction

> Historical-result note: the preserved uniform-baseline comparison used legacy floor assignment.
> The corrected runner uses nearest-level assignment and writes to a separate `_nearest` output
> directory; no replacement measurements are claimed here.

## Introduction

Phase 7 moves from the minimal research codec to the paper-style pipeline. The
goal is to reproduce the main reconstruction behavior of TurboQuant with a
uniform baseline, a Gaussian Lloyd-Max baseline, a theory-driven TurboQuant
quantizer, and a TurboQuant+ variant with calibrated norm correction.

This phase validates the paper-oriented code path in `turboquant_paper` rather
than the minimal educational implementation.

## Experimental Setup

### Parameters

- Dimensions: 128, 256, 512, 768, 1024, 1536
- Bitwidths: 2, 3, 4, 5, 6, 8
- Evaluation vectors per condition: 1000
- Calibration vectors per condition: 256
- Data models: Gaussian, sparse
- Methods: uniform, Lloyd-Max, TurboQuant, TurboQuant+

### Protocol

1. Generate normalized evaluation and calibration datasets.
2. Fit the Gaussian Lloyd-Max baseline directly from the spherical variance
   assumption.
3. Fit the TurboQuant quantizer from the spherical coordinate density.
4. Estimate a calibration scale for TurboQuant+ from the calibration set.
5. Measure MSE, cosine similarity, relative L2 error, reconstruction norm,
   and code utilization.

### Metrics

- MSE
- Cosine similarity
- Relative L2 error
- Code utilization
- Reconstruction norm
- Norm scale
- Compression ratio

## Results

### Reference Summary at d = 1536, 4 bits

| Source | Method | MSE | Cosine Similarity | Relative L2 | Reconstruction Norm | Norm Scale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian | Uniform | 6.173e-05 | 0.9557 | 0.3079 | 1.0464 | 1.0000 |
| Gaussian | Lloyd-Max | 6.220e-06 | 0.9952 | 0.0977 | 0.9962 | 1.0000 |
| Gaussian | TurboQuant | 6.219e-06 | 0.9952 | 0.0977 | 0.9962 | 1.0000 |
| Gaussian | TurboQuant+ | 6.219e-06 | 0.9952 | 0.0977 | 0.9950 | 0.9988 |
| Sparse | Uniform | 6.178e-05 | 0.9557 | 0.3080 | 1.0465 | 1.0000 |
| Sparse | Lloyd-Max | 6.199e-06 | 0.9952 | 0.0975 | 0.9965 | 1.0000 |
| Sparse | TurboQuant | 6.198e-06 | 0.9952 | 0.0975 | 0.9964 | 1.0000 |
| Sparse | TurboQuant+ | 6.197e-06 | 0.9952 | 0.0975 | 0.9953 | 0.9989 |

## Key Observations

- The uniform baseline is substantially worse than the paper-style methods at
  low bitwidths.
- Lloyd-Max and TurboQuant are nearly identical on the normalized sources in
  this reproduction.
- TurboQuant+ produces a small reconstruction-scale correction without changing
  cosine similarity.
- At d = 1536 and 4 bits, the calibrated scale changes MSE by less than 0.02%
  for either synthetic source.

## Conclusion

Phase 7 confirms that the paper-oriented TurboQuant pipeline is reproducible in
this repository. The theory-driven quantizer and the Gaussian Lloyd-Max
baseline converge to nearly the same reconstruction quality, and the
TurboQuant+ calibration step acts as a fine scale adjustment rather than a
separate rate-distortion gain.

## Artifacts

- [Conclusion](../../results/turboquant_minimal/phase_07_turboquant_reproduction/conclusion.md)
- [Statistics](../../results/turboquant_minimal/phase_07_turboquant_reproduction/statistics_summary.json)
- [Compressed detailed results](../../results/turboquant_minimal/phase_07_turboquant_reproduction/detailed_results.json.gz)
- [Figures](../../results/turboquant_minimal/phase_07_turboquant_reproduction/figures/)
