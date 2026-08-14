# TurboQuant-Inspired Quantization -- Project-Level Synthesis

Single source of truth for experiment conclusions:
`results/turboquant_inspired/**/conclusion.md`

## Research Program

The current experimental program investigates how rotation, scalar quantizer
choice, calibration, packing, and compact retrieval affect reconstruction,
storage, and search quality in the implemented TurboQuant-inspired pipeline.
The repository is a from-scratch implementation and empirical component study,
not a full paper reproduction.

## Retrieval fidelity boundary

The repository implements a stage-1-only TurboQuant-inspired scalar codec. The
TurboQuant paper's 1-bit QJL residual stage and unbiased inner-product
estimator are not implemented. Phase 8 retrieval findings therefore do not
evaluate the paper's complete inner-product pipeline.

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
- The validated normalized-SIFT cosine/IP retrieval run finds PQ ahead at 128
  and 256 bits/vector and OPQ ahead at 512 bits/vector. The M-scaled hardened
  artifact is the current quantitative retrieval result.

## Representative Evidence

### Figure A -- Quantizer design dominates the low-rate distortion gap

![Phase 4 rate-distortion comparison across uniform, optimized uniform, and Lloyd-Max quantizers.](phase_04_quantizer_comparison_nearest/figures/figure_02_rate_distortion.png)

**What to look at.** The x-axis is nominal compression ratio, and the y-axis
is MSE on a log scale.

**Observed pattern.** At low rates, the fixed-range uniform baseline sits above
the optimized-uniform and Lloyd-Max alternatives, while the two Lloyd-Max
variants nearly overlap.

**Interpretation.** The biggest low-rate reconstruction improvement comes from
better scalar quantizer design rather than from the specific Gaussian versus
sample-fitted Lloyd-Max choice.

### Figure B -- Rotation matters when it corrects source mismatch

![Phase 5 rotation ablation rate-distortion comparison for the tested sparse source.](phase_05_rotation_ablation_nearest/figures/figure_04_rate_distortion_comparison.png)

**What to look at.** Each panel fixes a dimension. The x-axis is compression
ratio, and the y-axis is MSE on a log scale for rotated and unrotated sparse
pipelines.

**Observed pattern.** The rotated curves remain far below the unrotated curves,
and the gap grows with dimension.

**Interpretation.** For the tested sparse source and fixed quantizer range,
rotation is a large practical effect because it redistributes energy into a
better-matched coordinate distribution.

### Figure C -- Hardened retrieval recall comparison

![Phase 8 recall versus resident footprint at 1M scale.](phase_08_faiss_rate_matched/phase08_sift_1m_hardened_batch256_8threads_20260813/figures/figure_04_quality_storage_tradeoff.png)

**What to look at.** The x-axis is resident index size in MiB, and the y-axis
is Recall@10. Error bars show uncertainty across the three hardened-run seeds.

**Observed pattern.** At matched storage points, PQ leads at 128 and 256
bits/vector and OPQ leads at 512 bits/vector. Both trained methods exceed the
stage-1-only TurboQuant Recall@10 at 256 and 512 bits/vector.

**Interpretation.** The hardened stage-1-only implementation does not
outperform the trained FAISS baselines in this normalized-SIFT cosine/IP
protocol.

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
5. The validated retrieval comparison finds that data-oblivious setup does not
   imply higher Recall@10 in this normalized-SIFT cosine/IP protocol; the
   hardened artifact is authoritative for this repository.

## What the Program Does Not Establish

The current artifacts do not prove Gaussianity, theoretical optimality,
algorithmic equivalence, universal rotation benefit, canonical SIFT1M L2
retrieval performance, or full reproduction of the TurboQuant paper. Phases
2--7 are
mostly single-seed studies, and the TurboQuant retrieval timings come from a
reference PyTorch implementation rather than matched production kernels.

## Authoritative Conclusions

- [Phase 1](phase_01_rotation_analysis/conclusion.md)
- [Phase 2](phase_02_bitwidth_study_nearest/conclusion.md)
- [Phase 3](phase_03_dimension_scaling_nearest/conclusion.md)
- [Phase 4](phase_04_quantizer_comparison_nearest/conclusion.md)
- [Phase 5a](phase_05_gaussianity_analysis/conclusion.md)
- [Phase 5b](phase_05_rotation_ablation_nearest/conclusion.md)
- [Phase 5c](phase_05_codebook_utilization_nearest/conclusion.md)
- [Phase 6](phase_06_bit_packing/conclusion.md)
- [Phase 7](phase_07_turboquant_component_study/conclusion.md)
- [Phase 8 hardened 1M run](phase_08_faiss_rate_matched/phase08_sift_1m_hardened_batch256_8threads_20260813/conclusion.md)
- [Phase 9](phase_09_component_reproduction/phase09_full_components_sift_20260804/conclusion.md)

## Historical Phase 8 Artifacts

These archived runs preserve provenance but use the superseded PQ/OPQ training
protocol. They are not authoritative for current retrieval claims.

- [20k validation run](phase_08_faiss_rate_matched/phase08_sift_validation_20k_20260804/conclusion.md)
- [100k intermediate run](phase_08_faiss_rate_matched/phase08_sift_intermediate_100k_20260804/conclusion.md)
- [1M large run](phase_08_faiss_rate_matched/phase08_sift_large_1m_20260804/conclusion.md)

## Documentation Hierarchy

```
results/turboquant_inspired/**/conclusion.md  authoritative experiment interpretation
docs/experiments/*.md                         experiment purpose, protocol, and result pointer
docs/results/*.md                             cross-experiment synthesis
```
