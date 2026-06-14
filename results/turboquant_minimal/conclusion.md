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

## Next Steps

Planned follow-up work includes Lloyd-Max quantization, Gaussianity analysis, bit packing, TurboQuant reproduction, FAISS evaluation, and paper reproduction.
