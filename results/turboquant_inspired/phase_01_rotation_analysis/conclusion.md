# Phase 1 Rotation Analysis -- Conclusion

- **Dimensions:** 512
- **Bitwidth:** 4 bits (16 reconstruction levels)
- **Source:** normalized Gaussian vectors, N(0, I) projected to unit sphere
- **Quantizer:** uniform scalar, nearest-level assignment, range +-4/sqrt(d)
- **Trials per study:** 200
- **Fixed-input study:** input seed 42, vary rotation seeds 0--199
- **Fixed-rotation study:** rotation seed 42, vary input seeds 0--199

## Research question

How much reconstruction variability is attributable to rotation randomness alone versus input randomness alone at one 512d/4b operating point?

## Motivation

The original Phase 1 design changed both the Gaussian input and the rotation seed at the same time. That was useful as a smoke test, but it could not separate the two sources of variability. This updated experiment isolates them with two 200-trial studies.

## Experimental design

Study A fixes one normalized Gaussian vector and varies only the rotation seed. Study B fixes one rotation seed and varies only the Gaussian input draw. Both studies use the same 512-dimensional, 4-bit nearest-level uniform pipeline.

## Results

| Study | Mean cosine | Cosine std | Mean MSE | MSE std | Mean unique codes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed input, vary rotation | 0.988384 | 0.000514 | 4.54e-05 | 2.01e-06 | 12.16 |
| Fixed rotation, vary input | 0.988366 | 0.000493 | 4.54e-05 | 1.93e-06 | 12.10 |

## Figure guide

### Figure 1 -- Reconstruction quality by study

![Reconstruction quality by isolated study.](figures/figure_01_reconstruction_quality.png)

The top row compares cosine similarity and MSE when only the rotation changes. The bottom row shows the same metrics when only the input draw changes.

### Figure 2 -- Code utilization by study

![Code utilization by isolated study.](figures/figure_02_code_utilization.png)

The top row compares unique-code counts and utilization for fixed input with variable rotation; the bottom row does the same for fixed rotation with variable input.

### Figure 3 -- Mean-and-uncertainty comparison

![Study-level mean and 95 percent confidence intervals.](figures/figure_03_study_comparison.png)

This figure compares study-level means with 95% confidence intervals for cosine, MSE, and unique-code count, making the relative variability contributions easy to inspect.

## Interpretation

At this operating point, varying only the rotation seed yields cosine std 0.000514 and MSE std 2.01e-06. Varying only the Gaussian input yields cosine std 0.000493 and MSE std 1.93e-06.

This isolates the earlier confound: the Phase 1 variability is not a single undifferentiated quantity. The updated design shows how much spread comes from rotation randomness alone and how much comes from changing the input sample.

## Limitations

- Only one operating point (512d, 4-bit, Gaussian source) is tested.
- Rotation sensitivity is estimated for one fixed vector, not across multiple fixed vectors.
- Input sensitivity is estimated for one fixed rotation, not across multiple fixed rotations.
- The result does not establish behavior for sparse, structured, or real embedding sources.

## Conclusion

It now supports a narrower and more defensible claim: local variability can be measured separately for rotation randomness and input randomness at the archived 512d/4b Gaussian operating point.

*Generated on 2026-08-10. Reproducible via `uv run experiments/01_rotation_analysis.py`.*