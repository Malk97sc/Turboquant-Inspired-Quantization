# TurboQuant Research Roadmap

## Objective

Develop and validate rotation-assisted vector quantization through reproducible, progressively
stronger experiments without presenting exploratory measurements as paper-level evidence.

## Completed phases

| Phase | Scope | Status | Primary experiment |
| --- | --- | --- | --- |
| 0 | Project, result persistence, statistics, tests, CI | Complete | Test suite and CI |
| 1 | Random rotation and minimal reconstruction | Complete | `01_rotation_analysis.py` |
| 2 | Bitwidth rate–distortion sweep | Complete | `02_bitwidth_study.py` |
| 3 | Dimension scaling and concentration | Complete | `03_dimension_scaling.py` |
| 4 | Uniform versus Lloyd–Max quantization | Complete | `04_quantizer_comparison.py` |
| 5 | Gaussianity, rotation ablation, code utilization | Complete | `05`–`07` |
| 6 | Physical bit packing | Complete | `08_bit_packing.py` |
| 7 | Implemented TurboQuant component comparison | Complete | `09_turboquant_reproduction.py` |
| 8 | Rate-matched retrieval evaluation infrastructure | Complete; new measurements pending | `10_faiss_evaluation.py` |
| 9 | Controlled component-reproduction runner | Complete; full paper reproduction pending | `11_paper_reproduction.py` |

“Complete” for Phases 8 and 9 means the methodology and runnable infrastructure are implemented.
No new benchmark result is claimed until those scripts are executed and their outputs reviewed.

Historical Phase 1–5 and Phase 7 artifacts involving uniform quantization use the legacy
floor-assignment rule. Corrected nearest-level runners are complete, write to separate `_nearest`
directories, and require fresh execution before replacement measurements can be claimed.

## Phase 8 protocol

- Compare PQ, OPQ, and TurboQuant at identical nominal bits per vector.
- Sweep multiple code rates and independent dataset/rotation seeds.
- Report Recall@1/10/100, build time, end-to-end query latency, compact payload, resident footprint,
  standard error, and 95% confidence intervals.
- Search TurboQuant compact codes directly rather than timing a decoded FP32 surrogate.
- Accept local `.npy` and `.fvecs` database/query pairs for real-data evaluation.

The old Phase 8 artifacts are preserved but explicitly classified as non-rate-matched exploratory
results. They do not support an algorithm ranking.

## Full paper reproduction remains open

The following work requires additional research engineering, external datasets, or independent
validation and is not represented as complete:

- RaBitQ implementation and comparison.
- Licensed or user-supplied SIFT, GIST, Deep, or embedding datasets at paper scale.
- Paper-specific optimized asymmetric-distance kernels and production latency measurements.
- Reproduction of named paper figures and tables against their exact protocols.
- Theoretical error-bound experiments and an explanation of any divergence from the paper.

The repository now provides dataset loaders, rate-matched benchmark configuration, compact-code
distance evaluation, multi-seed statistics, and a component-reproduction runner for this work.
