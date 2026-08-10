# Phase 1 -- Rotation Analysis

## Purpose

Establish how much combined input-draw and rotation-seed variation appears at a
single operating point before interpreting later mostly single-seed phases.

## Research Question

How stable is reconstruction quality across repeated 512-dimensional, 4-bit
uniform runs when both the sampled Gaussian input and the codec seed change?

## Methodology Summary

The experiment applies normalization, random rotation, and nearest-level
uniform scalar quantization in 10 trials. Each trial redraws the Gaussian input
vector and uses a different codec seed, so the result is a combined
input-and-rotation variation check rather than a pure seed-isolation study.

## Protocol

- 10 trials
- 512 dimensions
- 4-bit fixed-range uniform quantization
- nearest-level assignment
- dimension-scaled range `+-4/sqrt(d)`

## Authoritative Result

`results/turboquant_inspired/phase_01_rotation_analysis_nearest_512d_4b/conclusion.md`

## What This Experiment Establishes

- Reconstruction quality is tightly clustered at this operating point: mean
  cosine similarity is 0.98816 and mean MSE is 4.63e-05 across the 10 trials.
- Mean unique-code counts span 11 to 14 of 16 levels, with no clear monotonic
  relationship between code use and reconstruction quality.
- The result supports local stability at this specific 512d/4b condition.

## Limitations

- Input variation and rotation variation are confounded.
- Only one dimension, one bitrate, and one quantizer are tested.
- The result does not justify general single-seed uncertainty claims for later
  phases.

## Representative Figure

![Phase 1 reconstruction quality histogram](../assets/figures/phase-01-reconstruction-quality.png)

The left histogram shows cosine similarity and the right histogram shows MSE
across the 10 archived trials. Both distributions are narrow, which supports
local stability at this operating point without isolating the rotation seed as a
separate causal factor.

## Artifacts

`results/turboquant_inspired/phase_01_rotation_analysis_nearest_512d_4b/`
