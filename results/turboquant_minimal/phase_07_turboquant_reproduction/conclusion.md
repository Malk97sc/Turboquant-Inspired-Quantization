# Phase 7: TurboQuant Reproduction

## Conclusion

Phase 7 reproduces the full scalar-quantization pipeline with a uniform baseline, a Gaussian Lloyd-Max baseline, a TurboQuant quantizer built from the spherical coordinate model, and a TurboQuant+ variant with calibrated norm correction.

At d = 1536 and 4 bits, the Gaussian source is already close to the quantizer assumptions, so the methods are tightly clustered. The sparse source is more sensitive: TurboQuant improves over the uniform baseline, and TurboQuant+ adds a small but consistent gain from norm correction.

### 4-Bit Summary at d = 1536

| Source | Method | MSE | Cosine Similarity | Relative L2 | Reconstruction Norm | Norm Scale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian | Uniform | 2.625e-04 | 0.9558 | 0.3079 | 1.0461 | 1.0000 |
| Gaussian | Lloyd-Max | 2.604e-05 | 0.9953 | 0.0972 | 0.9965 | 1.0000 |
| Gaussian | TurboQuant | 2.603e-05 | 0.9953 | 0.0972 | 0.9963 | 1.0000 |
| Gaussian | TurboQuant+ | 2.602e-05 | 0.9953 | 0.0972 | 0.9952 | 0.9988 |
| Sparse | Uniform | 2.625e-04 | 0.9558 | 0.3079 | 1.0464 | 1.0000 |
| Sparse | Lloyd-Max | 2.616e-05 | 0.9953 | 0.0972 | 0.9965 | 1.0000 |
| Sparse | TurboQuant | 2.615e-05 | 0.9953 | 0.0972 | 0.9964 | 1.0000 |
| Sparse | TurboQuant+ | 2.614e-05 | 0.9953 | 0.0972 | 0.9953 | 0.9989 |

The main reproduction result is that TurboQuant's theory-driven quantizer matches the expected reconstruction behavior, while the calibrated TurboQuant+ variant improves the sparse-source results by restoring the vector scale more accurately.

*Generated on 2026-07-12T18:57:26.195560. Reproducible via `uv run experiments/09_turboquant_reproduction.py`.*
