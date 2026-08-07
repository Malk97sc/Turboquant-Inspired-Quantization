# Phase 7 -- TurboQuant Component Comparison

**Question:** How does the full TurboQuant pipeline (rotation + matched quantizer
+ calibration) compare to uniform and Lloyd-Max baselines?

**Pillars:** 2 -- Quantization Study, 3 -- Component Ablations

## Method

Compare four methods in a fully crossed design (6 dimensions x 6 bitwidths x 2
source distributions = 72 conditions):

- **Uniform:** Fixed-range +-4/sqrt(d) uniform scalar quantizer
- **Lloyd-Max:** Gaussian-fitted non-uniform quantizer with variance 1/d
- **TurboQuant:** Spherical-density quantizer
- **TurboQuant+:** TurboQuant with global norm calibration (256 vectors)

All methods share the same rotation matrix.

## Key Findings

- The three non-uniform methods (Lloyd-Max, TurboQuant, TurboQuant+) produce
  effectively identical reconstruction quality. Across all 72 conditions, MSE
  values differ by at most 0.2%.
- Lloyd-Max/TurboQuant reduces MSE by 2.4--5.4x relative to uniform at low
  bitrates (2--4 bits), converging at 8 bits.
- Norm calibration has negligible effect: calibration scale factors cluster
  within 0.3% of unity, and TurboQuant+ MSE differs from TurboQuant by at most
  0.16%.
- After rotation, Gaussian and sparse source distributions produce nearly
  identical results for all non-uniform methods.

## Interpretation

The TurboQuant pipeline achieves its reconstruction quality through two
components: random rotation (which regularizes the source distribution)
and non-uniform scalar quantization (which exploits the resulting approximately
Gaussian marginals). The specific TurboQuant quantizer design and calibration
step provide no measurable benefit over a simple Gaussian Lloyd-Max quantizer
in this implementation. The dominant performance lever is the choice between
uniform and non-uniform quantization, not among non-uniform quantizer designs.

## Detailed Report

Detailed report at `results/turboquant_minimal/phase_07_turboquant_reproduction_nearest/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_07_turboquant_reproduction_nearest/`
