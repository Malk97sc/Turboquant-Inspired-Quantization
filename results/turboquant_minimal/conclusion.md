# TurboQuant Minimal -- Project-Level Synthesis

Single source of truth for experiment conclusions:
`results/turboquant_minimal/**/conclusion.md`

## Research Program

The current experimental program investigates how rotation, scalar quantizer
choice, calibration, packing, and compact retrieval affect reconstruction,
storage, and search quality in the implemented TurboQuant pipeline. The
repository is a from-scratch implementation and empirical component study, not a
full paper reproduction.

## Strongest Findings

- Source-matched non-uniform quantizers provide the dominant low-rate
  reconstruction gain relative to the fixed-range uniform baseline used here.
- For the tested `sqrt(d)`-sparse source and fixed `+-4/sqrt(d)` range,
  rotation can reduce MSE by very large factors; for the tested isotropic
  Gaussian source, rotation is close to neutral.
- Gaussian Lloyd-Max and spherical-density codebooks are numerically close in
  mean reconstruction error across both the synthetic Phase 7 sweep and the
  broader Phase 9 component sweep.
- Held-out global norm calibration has little average effect on reconstruction
  error in the evaluated regimes.
- Bit packing is exactly reversible in all tested conditions and realizes the
  expected aligned storage savings.
- On normalized-SIFT cosine/IP retrieval, PQ or OPQ achieves higher Recall@10
  than the current TurboQuant implementation at 256 and 512 bits/vector across
  the archived 20k, 100k, and 1M database scales.

## What the Program Establishes

Collectively, the experiments support a consistent current research story:

1. Rotation mainly matters when it changes how well a fixed scalar quantizer
   matches the coordinate distribution of the source.
2. Most low-rate reconstruction improvement comes from moving from a mismatched
   fixed-range uniform quantizer to a source-matched non-uniform design.
3. Within the implemented non-uniform family, spherical-density weighting and
   held-out norm calibration add little mean-MSE separation from Gaussian
   Lloyd-Max.
4. Logical rate reductions carry through to compact physical storage via
   lossless bit packing.
5. Faster data-oblivious setup does not imply higher retrieval recall on the
   normalized-SIFT cosine/IP benchmark used here.

## What the Program Does Not Establish

The current artifacts do not prove Gaussianity, theoretical optimality,
algorithmic equivalence, universal rotation benefit, canonical SIFT1M L2
retrieval performance, or full TurboQuant-paper reproduction. Phases 2--7 are
mostly single-seed studies, and the TurboQuant retrieval timings come from a
reference PyTorch implementation rather than matched production kernels.

## Authoritative Conclusions

- [Phase 1](phase_01_rotation_analysis_nearest_512d_4b/conclusion.md)
- [Phase 2](phase_02_bitwidth_study_nearest/conclusion.md)
- [Phase 3](phase_03_dimension_scaling_nearest/conclusion.md)
- [Phase 4](phase_04_quantizer_comparison_nearest/conclusion.md)
- [Phase 5a](phase_05_gaussianity_analysis/conclusion.md)
- [Phase 5b](phase_05_rotation_ablation_nearest/conclusion.md)
- [Phase 5c](phase_05_codebook_utilization_nearest/conclusion.md)
- [Phase 6](phase_06_bit_packing/conclusion.md)
- [Phase 7](phase_07_turboquant_reproduction_nearest/conclusion.md)
- [Phase 8 20k validation run](phase_08_faiss_rate_matched/phase08_sift_validation_20k_20260804/conclusion.md)
- [Phase 8 100k intermediate run](phase_08_faiss_rate_matched/phase08_sift_intermediate_100k_20260804/conclusion.md)
- [Phase 8 1M large run](phase_08_faiss_rate_matched/phase08_sift_large_1m_20260804/conclusion.md)
- [Phase 9](phase_09_component_reproduction/phase09_full_components_sift_20260804/conclusion.md)

## Documentation Hierarchy

```
results/turboquant_minimal/**/conclusion.md   authoritative experiment interpretation
docs/experiments/*.md                         experiment purpose, protocol, and result pointer
docs/results/*.md                             cross-experiment synthesis
```
