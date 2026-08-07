# Phase 1 -- Rotation Analysis

**Question:** Does random rotation make coordinate distributions more predictable
for scalar quantization?

**Pillar:** 1 -- Mathematical Foundations

## Method

Apply the TurboQuant pipeline (normalize, rotate, quantize at 4 bits) to Gaussian
vectors and measure reconstruction quality across 10 independent rotation seeds.

**Configuration:** 512 dimensions, 4-bit uniform quantization, nearest-level
assignment, dimension-scaled range +-4/sqrt(d).

## Key Findings

- Cosine similarity of 0.9882 +/- 0.0004 across 10 seeds. No trial deviates
  from the mean by more than one standard deviation.
- MSE standard deviation is approximately 3% of the mean: the pipeline is
  highly seed-stable.
- Unique codes range from 11 to 14 out of 16 available levels (77--88%
  utilization), consistently high across seeds.
- No systematic relationship between code utilization and reconstruction quality.

## Interpretation

The experiment establishes that reconstruction quality is stable across random
rotation seeds for this operating point. The low seed sensitivity justifies the
use of a single fixed rotation seed in subsequent experiments where other
variables (bitwidth, dimension, quantizer) are the focus.

Detailed report at `results/turboquant_minimal/phase_01_rotation_analysis_nearest_512d_4b/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_01_rotation_analysis_nearest_512d_4b/`
