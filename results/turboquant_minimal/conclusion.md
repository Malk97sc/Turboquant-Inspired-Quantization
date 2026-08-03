# TurboQuant Minimal Project Overview

> **Historical uniform-baseline note:** Phase 1–5 and Phase 7 measurements involving the uniform
> quantizer used the legacy floor-assignment rule. The corrected nearest-level implementation writes
> to separate `_nearest` directories; no replacement measurements are claimed here.

TurboQuant Minimal is organized as a research-first evaluation of rotation-assisted uniform quantization. The project validates the compression pipeline empirically before extending it to more advanced quantizers.

## Phase 1: Rotation Analysis

Phase 1 established the baseline behavior of the pipeline at 4 bits with random rotation. The experiment showed stable reconstruction quality, consistent code utilization, and low sensitivity to the random rotation seed.

Artifacts:

- [Conclusions](phase_01_rotation_analysis/conclusion.md)
- [Statistics](phase_01_rotation_analysis/statistics_summary.json)
- [Detailed results](phase_01_rotation_analysis/detailed_results.json)
- [Figures](phase_01_rotation_analysis/figures/)

## Phase 2: Bitwidth Study

Phase 2 swept bitwidths from 2 to 8 bits on a fixed dataset of normalized 1536-dimensional random vectors. The results show a clear rate-distortion tradeoff: cosine similarity increases monotonically, MSE decays rapidly, and 5-bit quantization offers a strong balance between quality and compression.

Artifacts:

- [Conclusion](phase_02_bitwidth_study/conclusion.md)
- [Statistics](phase_02_bitwidth_study/statistics_summary.json)
- [Detailed results](phase_02_bitwidth_study/detailed_results.json)
- [Figures](phase_02_bitwidth_study/figures/)

## Phase 3: Dimension Scaling

Phase 3 evaluated the same 4-bit pipeline across dimensions from 128 to 3072. The results confirm that reconstruction quality is dimension-invariant, the theoretical standard deviation scaling holds with sub-1% error, and Gaussianity improves as dimension increases.

Artifacts:

- [Conclusion](phase_03_dimension_scaling/conclusion.md)
- [Statistics](phase_03_dimension_scaling/statistics_summary.json)
- [Detailed results](phase_03_dimension_scaling/detailed_results.json)
- [Figures](phase_03_dimension_scaling/figures/)

## Phase 4: Quantizer Comparison

Phase 4 compares the uniform baseline with Gaussian and sample-fitted Lloyd–Max scalar quantizers
at fixed rates. The archived report contains the original measurements and their limitations.

Artifacts:

- [Conclusion](phase_04_quantizer_comparison/conclusion.md)
- [Statistics](phase_04_quantizer_comparison/statistics_summary.json)
- [Detailed results](phase_04_quantizer_comparison/detailed_results.json)
- [Figures](phase_04_quantizer_comparison/figures/)

## Phase 5: Theory Validation

Phase 5 validates the source-model assumptions behind TurboQuant Minimal and isolates the role of random rotation. The Gaussianity analysis confirms the $N(0, 1/d)$ coordinate law, the rotation ablation shows that rotation improves reconstruction for sparse structured inputs, and the codebook utilization study shows that sparse inputs only approach balanced code usage after rotation.

Artifacts:

- [Gaussianity Conclusion](phase_05_gaussianity_analysis/conclusion.md)
- [Rotation Ablation Conclusion](phase_05_rotation_ablation/conclusion.md)
- [Codebook Utilization Conclusion](phase_05_codebook_utilization/conclusion.md)

## Phase 6: Physical Compression

Phase 6 measures the practical storage cost of packing quantized codes into compact byte streams. The bit packing study shows that 2-bit and 4-bit packing deliver the expected reductions against `uint8` storage, 8-bit packing is neutral, and padding overhead only appears when dimensions are not aligned with the packing boundary.

Artifacts:

- [Bit Packing Conclusion](phase_06_bit_packing/conclusion.md)

## Phase 7: TurboQuant Reproduction

Phase 7 reproduces the full TurboQuant quantization pipeline using a uniform baseline, a Gaussian Lloyd-Max baseline, a theory-driven TurboQuant quantizer, and a calibrated TurboQuant+ variant. The dominant gain comes from source-matched non-uniform quantization: Lloyd-Max and TurboQuant substantially outperform the uniform baseline and remain nearly equivalent to each other, while the global TurboQuant+ scale produces only a fine MSE and norm adjustment.

Artifacts:

- [TurboQuant Reproduction Conclusion](phase_07_turboquant_reproduction/conclusion.md)
- [Statistics](phase_07_turboquant_reproduction/statistics_summary.json)
- [Compressed detailed results](phase_07_turboquant_reproduction/detailed_results.json.gz)
- [Figures](phase_07_turboquant_reproduction/figures/)

## Phase 8: FAISS Evaluation

The archived Phase 8 run measured downstream retrieval behavior with FAISS, but it allocated 128
bits/vector to PQ/OPQ and 512 bits/vector to TurboQuant. Its numerical artifacts are retained for
provenance, not as a valid algorithm comparison. The corrected benchmark now performs an exactly
rate-matched sweep over multiple seeds and writes new results to a separate directory.

Artifacts:

- [FAISS Evaluation Conclusion](phase_08_faiss_evaluation/conclusion.md)
- [Statistics](phase_08_faiss_evaluation/statistics_summary.json)
- [Detailed results](phase_08_faiss_evaluation/detailed_results.json)
- [Figures](phase_08_faiss_evaluation/figures/)

## Next Steps

The Phase 9 component-reproduction runner is implemented. Full paper reproduction still requires
external datasets, RaBitQ, and paper-specific production kernels; no results are fabricated for
those missing components.
