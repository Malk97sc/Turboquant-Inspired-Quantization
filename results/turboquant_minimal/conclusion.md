# TurboQuant Minimal Project Overview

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

Phase 8 measures downstream retrieval behavior with FAISS rather than reconstruction quality alone. On a 20,000-vector clustered benchmark, 4-bit TurboQuant preserves Recall@1 at 1.0000, reaches Recall@10 of 0.4507 and Recall@100 of 0.8118, and reduces the compact representation by 8.00x relative to FP32. PQ and OPQ use less resident memory and search faster, but produce substantially lower recall in this configuration.

Artifacts:

- [FAISS Evaluation Conclusion](phase_08_faiss_evaluation/conclusion.md)
- [Statistics](phase_08_faiss_evaluation/statistics_summary.json)
- [Detailed results](phase_08_faiss_evaluation/detailed_results.json)
- [Figures](phase_08_faiss_evaluation/figures/)

## Next Steps

The remaining roadmap item is the controlled paper reproduction in phase 9.
