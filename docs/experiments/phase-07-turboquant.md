# Phase 7 -- TurboQuant Component Comparison

## Purpose

Test whether the full spherical-density TurboQuant pipeline and its held-out
norm calibration provide measurable reconstruction gains beyond Gaussian
Lloyd-Max and the fixed-range uniform baseline.

Norm-Calibrated TurboQuant is a repository-defined global-scale extension, not
a paper-defined TurboQuant variant. This reconstruction-only phase does not
implement or evaluate the paper's QJL residual or unbiased-IP stage.

## Research Question

How do uniform, Gaussian Lloyd-Max, spherical-density TurboQuant, and
Norm-Calibrated TurboQuant compare across dimensions, bitwidths, and the two synthetic source
families used in this study?

## Methodology Summary

The experiment evaluates four methods over a fully crossed synthetic design:
six dimensions, six bitwidths, and two normalized source models. All methods
share the same rotation matrix so the comparison isolates quantizer and
calibration choices.

## Protocol

- dimensions `128, 256, 512, 768, 1024, 1536`
- bitwidths `2, 3, 4, 5, 6, 8`
- normalized Gaussian and normalized sparse sources
- 72 total conditions
- 256 calibration vectors for Norm-Calibrated TurboQuant

## Authoritative Result

`results/turboquant_inspired/phase_07_turboquant_component_study/conclusion.md`

## What This Experiment Establishes

- The large low-rate gap is between fixed-range uniform and the non-uniform
  quantizers, not between Gaussian and spherical density weighting.
- Gaussian Lloyd-Max and spherical-density TurboQuant differ by at most 0.22%
  in mean MSE across the 72 measured conditions.
- Held-out global norm calibration has negligible average effect, with
  condition-level MSE changes bounded between a 0.20% reduction and a 0.01%
  increase.
- The measured source dependence among the non-uniform methods is small over
  most of the sweep and grows modestly at 8 bits.

## Limitations

- Synthetic sources only, with one shared rotation seed.
- Reconstruction metrics only; no downstream retrieval is measured here.
- Close numerical behavior does not by itself establish algorithmic
  equivalence.

## Representative Figure

![Phase 7 MSE gain over the uniform baseline](../assets/figures/phase-07-mse-gain.png)

The y-axis is `uniform MSE / method MSE`, so larger values mean larger
improvement over the fixed-range baseline. The main gain is the move to any of
the three non-uniform methods at low rate; the differences among Lloyd-Max,
TurboQuant, and Norm-Calibrated TurboQuant are visually negligible at this scale.

## Artifacts

`results/turboquant_inspired/phase_07_turboquant_component_study/`
