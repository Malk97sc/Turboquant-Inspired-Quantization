# Experiments Overview

The project includes 11 controlled experiments organized around five research
pillars. Each experiment has a detailed conclusion report in its result
directory.

| Exp | Script | Pillar | Question |
|-----|--------|--------|----------|
| 01 | `01_rotation_analysis.py` | 1 | Is reconstruction quality stable across random rotation seeds? |
| 02 | `02_bitwidth_study.py` | 2 | How does distortion change with bitrate? |
| 03 | `03_dimension_scaling.py` | 1 | How does dimensionality affect quantization error and Gaussianity? |
| 04 | `04_quantizer_comparison.py` | 2 | How do uniform and Lloyd-Max quantizers compare across bitrates? |
| 05 | `05_gaussianity_analysis.py` | 1 | Do rotated coordinates follow N(0, 1/d)? |
| 06 | `06_rotation_ablation.py` | 3 | Does rotation improve reconstruction for sparse inputs? |
| 07 | `07_codebook_utilization.py` | 3 | How does rotation affect codebook usage and entropy? |
| 08 | `08_bit_packing.py` | 4 | What is the actual storage reduction from bit packing? |
| 09 | `09_turboquant_reproduction.py` | 2,3 | How does full TurboQuant compare to Gaussian Lloyd-Max? |
| 10 | `10_faiss_evaluation.py` | 5 | How does TurboQuant retrieval compare to rate-matched PQ/OPQ? |
| 11 | `11_paper_reproduction.py` | 3 | Which TurboQuant components matter most? |

## Experiment pages

- [Phase 1 -- Rotation Analysis](phase-01-rotation.md)
- [Phase 2 -- Bitwidth Study](phase-02-bitwidth.md)
- [Phase 3 -- Dimension Scaling](phase-03-dimension.md)
- [Phase 4 -- Quantizer Comparison](phase-04-quantizers.md)
- [Phase 5 -- Theory Validation](phase-05-theory.md)
- [Phase 6 -- Bit Packing](phase-06-packing.md)
- [Phase 7 -- TurboQuant Reproduction](phase-07-turboquant.md)
- [Phase 8 -- Retrieval Evaluation](phase-08-retrieval.md)
- [Phase 9 -- Component Reproduction](phase-09-reproduction.md)

## Running

```bash
uv run experiments/01_rotation_analysis.py
```

All runners accept `--output-dir`. Use `--help` for parameters.
