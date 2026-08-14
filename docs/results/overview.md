# Results Overview

The project's experimental results are organized into a hierarchy:

- **Result directories** under `results/turboquant_inspired/` contain raw
  artifacts (JSON, CSV, PNG) with detailed `conclusion.md` reports.
- **Experiment pages** under `docs/experiments/` provide curated explanations
  and link to the detailed reports.
- **Results synthesis pages** (this section) provide cross-experiment analysis.

Single source of truth for experiment conclusions:
`results/turboquant_inspired/**/conclusion.md`

Phase 8's hardened M-scaled PQ/OPQ rerun is a complete authoritative artifact:
its summary, CSV, figures, and conclusion were generated and validated.
Earlier Phase 8 directories remain historical evidence and are not the
authoritative basis for current retrieval claims. All retrieval results
refer to the stage-1-only TurboQuant-inspired implementation; the paper's QJL
residual stage and unbiased inner-product estimator are absent.

Selected documentation figures under `docs/assets/figures/` are presentation
copies for the MkDocs site only. Their authoritative source remains the
corresponding artifact under `results/turboquant_inspired/**/figures/`.

## Representative Evidence

![Quantization rate-distortion evidence](../assets/figures/phase-04-rate-distortion.png)

![Physical compression evidence](../assets/figures/phase-06-compression-ratio.png)

![Retrieval tradeoff evidence at 1M scale](../assets/figures/phase-08-1m-quality-storage-tradeoff.png)

The retrieval figure is an archived presentation copy. See the Phase 8 result
page for the hardened-run status before interpreting it quantitatively.

![Component-level reproduction evidence on real SIFT](../assets/figures/phase-09-real-sift-normalized-mse.png)

## Result Categories

### Quantization

Rotation, Gaussianity, quantizer comparison, codebook behavior, and
calibration findings from Phases 1--5, 7, and 9.

[Quantization results](quantization.md)

### Compression

Bit packing, storage reduction, and padding overhead from Phase 6.

[Compression results](compression.md)

### Retrieval

Rate-matched FAISS evaluation against PQ/OPQ on normalized SIFT from
Phase 8.

[Retrieval results](retrieval.md)

### Component Reproduction

Multi-factor controlled sweep isolating the contribution of each
TurboQuant component from Phase 9.

[Reproduction results](reproduction.md)

## Authoritative Result Directories

| Experiment | Directory |
|-----------|-----------|
| Phase 1 -- Rotation Analysis | `phase_01_rotation_analysis/` |
| Phase 2 -- Bitwidth Study | `phase_02_bitwidth_study_nearest/` |
| Phase 3 -- Dimension Scaling | `phase_03_dimension_scaling_nearest/` |
| Phase 4 -- Quantizer Comparison | `phase_04_quantizer_comparison_nearest/` |
| Phase 5 -- Theory Validation | `phase_05_gaussianity_analysis/`, `phase_05_rotation_ablation_nearest/`, `phase_05_codebook_utilization_nearest/` |
| Phase 6 -- Bit Packing | `phase_06_bit_packing/` |
| Phase 7 -- TurboQuant Component Study | `phase_07_turboquant_component_study/` |
| Phase 8 -- FAISS Evaluation | `phase_08_faiss_rate_matched/phase08_sift_1m_hardened_batch256_8threads_20260813/` |
| Phase 9 -- Component Reproduction | `phase_09_component_reproduction/` |
