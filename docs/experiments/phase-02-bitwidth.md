# Phase 2 -- Bitwidth Study

## Purpose

Measure the rate-distortion behavior of the current fixed-range nearest-level
uniform quantizer before comparing it with optimized and non-uniform baselines.

## Research Question

How do distortion, cosine similarity, and code-use diagnostics change as the
available bit budget increases from 2 to 8 bits?

## Methodology Summary

The experiment sweeps six bitwidths on normalized 1536-dimensional Gaussian
vectors while holding the rotation matrix fixed. It reports MSE, cosine
similarity, relative L2 error, and mean per-vector code utilization.

## Protocol

- 1,000 evaluation vectors
- seed 42
- 1536 dimensions
- bitwidths `2, 3, 4, 5, 6, 8`
- fixed-range uniform quantizer
- nearest-level assignment

## Authoritative Result

`results/turboquant_inspired/phase_02_bitwidth_study_nearest/conclusion.md`

## What This Experiment Establishes

- Cosine similarity rises monotonically from 0.819 at 2 bits to 0.99996 at
  8 bits.
- MSE falls by about 4x per added bit over the measured range; the 6-to-8-bit
  drop is 15.7x, consistent with that overall trend.
- Mean per-vector code utilization decreases from near-full occupancy at low
  bitwidth to 65.2% at 8 bits, motivating the later non-uniform comparisons.
- The experiment characterizes the tradeoff curve, but it does not define a
  universally best operating point.

## Limitations

- One source distribution, one dimension, and one rotation seed.
- Physical storage is not measured here; the compression ratios are nominal
  logical payloads.
- The experiment evaluates only the fixed-range uniform quantizer.

## Representative Figure

![Phase 2 reconstruction and distortion trends](../assets/figures/phase-02-reconstruction-trends.png)

Bitwidth is on the x-axis in all three panels. Cosine similarity rises
monotonically while MSE and relative L2 error fall smoothly, making this the
baseline rate-distortion curve used by later quantizer-comparison phases.

## Artifacts

`results/turboquant_inspired/phase_02_bitwidth_study_nearest/`
