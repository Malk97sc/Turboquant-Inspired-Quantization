# Phase 9 -- Component Reproduction

**Question:** Which TurboQuant components matter most under a controlled
multi-factor sweep?

**Pillar:** 3 -- Component Ablations

## Method

1,980-observation sweep over dimensions 64--768, rates 1--8 bits/dim, five seeds
(40--44), Gaussian/sparse/real SIFT sources. Compares nearest-level uniform,
optimized-uniform, Gaussian Lloyd-Max, spherical-density quantization, plus
rotation, calibration, and unit-renormalization ablations. 2,048 evaluation
vectors and 512 calibration vectors per synthetic condition.

## Key Findings

- Source-matched Lloyd-Max quantization provides the dominant low-rate gain:
  29.0x, 5.3x, 3.0x, and 2.3x normalized-MSE reduction at 1, 2, 3, and 4 bits
  on real SIFT (relative to rotated uniform).
- Spherical and Gaussian codebooks are effectively equivalent after rotation:
  mean normalized-MSE difference within 0.1% across Gaussian, sparse, and SIFT
  workloads.
- Random rotation is essential for sparse and structured inputs but neutral for
  isotropic Gaussian data. Removing rotation raises sparse normalized MSE by
  3.6x at 1 bit and 30.9x at 4 bits.
- Global norm calibration changes normalized MSE by less than 0.12% on average.
- Unit renormalization eliminates norm error and preserves cosine but harms MSE
  at 1--2 bits and modestly helps from 3 bits upward.

## Scope

This is a **component reproduction**, not a full paper reproduction. The
following are explicitly outside scope and not represented as complete:

- RaBitQ implementation and comparison
- Paper-specific optimized asymmetric-distance kernels
- Production latency measurements
- Canonical SIFT1M L2 evaluation
- Reproduction of named paper figures and tables against exact protocols

## Detailed Report

Detailed report at `results/turboquant_minimal/phase_09_component_reproduction/phase09_full_components_sift_20260804/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_09_component_reproduction/`
