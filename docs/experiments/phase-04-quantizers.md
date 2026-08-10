# Phase 4 -- Quantizer Comparison

## Purpose

Compare whether the major low-rate distortion gains come from non-uniform level
placement, from range optimization, or from sample-fitted calibration.

## Research Question

How do fixed-range uniform, optimized-range uniform, Gaussian-density
Lloyd-Max, and sample-fitted Lloyd-Max quantizers compare across bitrates?

## Methodology Summary

All methods are evaluated on the same rotated 1536-dimensional normalized
Gaussian vectors. The study holds the evaluation vectors fixed while varying the
quantizer design and bit budget.

## Protocol

- 1,000 evaluation vectors
- 256 calibration vectors for the sample-fitted method
- 1536 dimensions
- bitwidths `2, 3, 4, 5, 6, 8`
- shared rotation matrix across methods

## Authoritative Result

`results/turboquant_inspired/phase_04_quantizer_comparison_nearest/conclusion.md`

## What This Experiment Establishes

- Gaussian Lloyd-Max reduces MSE by 3.00x at 2 bits and 2.40x at 4 bits
  relative to the fixed-range uniform baseline.
- Optimized-range uniform captures most of that low-rate gain through better
  clipping alone: 2.96x at 2 bits versus 3.00x for Gaussian Lloyd-Max.
- Gaussian-density and sample-fitted Lloyd-Max remain within 0.93% in mean MSE
  across the full sweep.
- By 8 bits, all four methods are close in mean MSE, so the low-rate advantage
  does not persist indefinitely.

## Limitations

- One normalized-Gaussian source, one dimension, and one rotation seed.
- The comparison is about current implemented quantizers, not every possible
  uniform or non-uniform design.
- The experiment measures reconstruction only, not downstream retrieval.

## Representative Figure

![Phase 4 rate-distortion tradeoff](../assets/figures/phase-04-rate-distortion.png)

The horizontal axis is nominal compression ratio and the vertical axis is MSE on
a log scale. The optimized-uniform and Lloyd-Max curves close most of the gap to
the fixed-range uniform baseline at 2 to 4 bits, while the learned and
Gaussian-density Lloyd-Max variants remain nearly identical.

## Artifacts

`results/turboquant_inspired/phase_04_quantizer_comparison_nearest/`
