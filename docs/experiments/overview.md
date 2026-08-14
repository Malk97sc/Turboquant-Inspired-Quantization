# Experiments Overview

The project includes 11 controlled experiment runners organized into nine
conceptual phases. The pages in this section explain why each experiment was
run and how to interpret it. The authoritative scientific interpretation lives
in `results/turboquant_inspired/**/conclusion.md`.

Runner numbers and conceptual phase numbers diverge after runner 05: runners
05--07 correspond to the three Phase 5 sub-experiments, and runners 08--11
produce conceptual Phases 6--9.

| Exp | Script | Phase | Pillar | Primary question |
| --- | --- | --- | --- | --- |
| 01 | `01_rotation_analysis.py` | 1 | 1 | How much variability comes from rotation randomness alone versus input randomness alone at one operating point? |
| 02 | `02_bitwidth_study.py` | 2 | 2 | How does distortion change as bitrate increases? |
| 03 | `03_dimension_scaling.py` | 3 | 1 | How does dimension affect distortion, code use, and coordinate diagnostics? |
| 04 | `04_quantizer_comparison.py` | 4 | 2 | How do fixed-range uniform, optimized uniform, and Lloyd-Max quantizers compare? |
| 05 | `05_gaussianity_analysis.py` | 5a | 1 | How close are rotated normalized-Gaussian coordinates to the finite-sphere or Gaussian model? |
| 06 | `06_rotation_ablation.py` | 5b | 3 | How much does rotation matter for the tested sparse source? |
| 07 | `07_codebook_utilization.py` | 5c | 3 | How does rotation change entropy and effective code use? |
| 08 | `08_bit_packing.py` | 6 | 4 | How much physical storage reduction does bit packing deliver? |
| 09 | `09_turboquant_reproduction.py` | 7 | 2, 3 | How close are the implemented TurboQuant-inspired components to a Gaussian Lloyd-Max baseline? |
| 10 | `10_faiss_evaluation.py` | 8 | 5 | How does TurboQuant retrieval compare with rate-matched PQ and OPQ? |
| 11 | `11_paper_reproduction.py` | 9 | 3 | Which implemented TurboQuant components change the measured outcome most? |

## Navigation

- [Phase 1 -- Rotation Analysis](phase-01-rotation.md)
- [Phase 2 -- Bitwidth Study](phase-02-bitwidth.md)
- [Phase 3 -- Dimension Scaling](phase-03-dimension.md)
- [Phase 4 -- Quantizer Comparison](phase-04-quantizers.md)
- [Phase 5 -- Theory Validation](phase-05-theory.md)
- [Phase 6 -- Bit Packing](phase-06-packing.md)
- [Phase 7 -- TurboQuant Component Comparison](phase-07-turboquant.md)
- [Phase 8 -- Retrieval Evaluation](phase-08-retrieval.md)
- [Phase 9 -- Component Reproduction](phase-09-reproduction.md)

## Representative Visuals

![Phase 4 quantizer rate-distortion comparison](../assets/figures/phase-04-rate-distortion.png)

The quantization experiments isolate the main low-rate effect: better scalar
quantizer design materially improves distortion relative to the fixed uniform
baseline.

![Phase 6 compression ratio versus dimension](../assets/figures/phase-06-compression-ratio.png)

The systems experiments then track which logical rate reductions survive
physical storage. Packing is the bridge from bits-per-dimension claims to actual
bytes.

![Phase 8 quality-storage tradeoff at 1M scale](../assets/figures/phase-08-1m-quality-storage-tradeoff.png)

The retrieval experiment closes the loop by testing whether compact codes
remain competitive once recall, latency, and resident footprint are measured
jointly.

The displayed Phase 8 figure is historical. Use the validated hardened result
directory for the current retrieval ranking and figures.

## Running

```bash
uv run experiments/01_rotation_analysis.py
```

All runners accept `--output-dir`. Use `--help` for parameters.
