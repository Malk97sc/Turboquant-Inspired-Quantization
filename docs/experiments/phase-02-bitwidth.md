# Phase 2 -- Bitwidth Study

**Question:** How does reconstruction distortion change as the available bitrate
changes?

**Pillar:** 2 -- Quantization Study

## Method

Sweep bitwidths from 2 to 8 bits on normalized 1536-dimensional random Gaussian
vectors (1000 vectors, seed 42), measuring MSE, cosine similarity, relative L2
error, and code utilization. Single rotation matrix throughout.

**Configuration:** 1536 dimensions, bitwidths [2, 3, 4, 5, 6, 8], uniform
quantizer with nearest-level assignment.

## Key Findings

- Cosine similarity increases monotonically from 0.819 (2 bits) to 0.99996
  (8 bits).
- MSE decays approximately 4x per added bit from 2 to 5 bits; decay slows at
  6 and 8 bits as error approaches numerical precision floor.
- 5-bit quantization (cosine 0.9972, 6.4x compression vs FP32) represents a
  strong quality/compression balance point.
- Code utilization decreases with bitrate (from 99.9% at 2 bits to 65.2% at
  8 bits). This occurs because a uniform quantizer cannot populate all levels
  equally from approximately Gaussian coordinates, and the effect is more
  pronounced when there are more levels.
- The declining code utilization at higher bitrates motivates the non-uniform
  quantizer design evaluated in Phases 4 and 7.

## Detailed Report

Detailed report at `results/turboquant_minimal/phase_02_bitwidth_study_nearest/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_02_bitwidth_study_nearest/`
