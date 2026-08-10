# Phase 1 -- Rotation Analysis

## Purpose

Establish how much variation comes from rotation randomness alone versus input
randomness alone at a single operating point before interpreting later mostly
single-seed phases.

## Research Question

How stable is reconstruction quality across repeated 512-dimensional, 4-bit
uniform runs when either the sampled Gaussian input changes with fixed
rotation, or the rotation changes with fixed input?

## Methodology Summary

The experiment applies normalization, random rotation, and nearest-level
uniform scalar quantization in two isolated 200-trial studies. One study fixes
the input vector and varies only the rotation seed. The other fixes the
rotation seed and varies only the Gaussian input draw.

## Protocol

- 200 trials per study
- 512 dimensions
- 4-bit fixed-range uniform quantization
- nearest-level assignment
- dimension-scaled range `+-4/sqrt(d)`
- fixed-input seed `42` with rotation seeds `0--199`
- fixed-rotation seed `42` with input seeds `0--199`

## Authoritative Result

`results/turboquant_inspired/phase_01_rotation_analysis/conclusion.md`

## What This Experiment Establishes

- Both isolated studies are tightly clustered at this operating point: cosine
  means are 0.988384 and 0.988366, and both mean MSE values round to 4.54e-05.
- Rotation-only variability and input-only variability are numerically similar:
  cosine std is 0.000514 versus 0.000493, and MSE std is 2.01e-06 versus
  1.93e-06.
- Mean unique-code counts are 12.16 and 12.10 out of 16 levels, with observed
  ranges of 10 to 14 in both studies.

## Limitations

- Only one dimension, one bitrate, and one quantizer are tested.
- Rotation sensitivity is estimated for one fixed vector and input sensitivity
  for one fixed rotation.
- The result still does not justify general single-seed uncertainty claims for
  later phases.

## Representative Figure

![Phase 1 reconstruction quality histogram](../assets/figures/phase-01-reconstruction-quality.png)

The top row shows cosine similarity and MSE when only the rotation changes. The
bottom row shows the same metrics when only the Gaussian input changes. Both
distributions are narrow, and the two studies land at nearly identical scales
of variability.

## Artifacts

`results/turboquant_inspired/phase_01_rotation_analysis/`
