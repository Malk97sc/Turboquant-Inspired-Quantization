# Phase 1 Rotation Analysis -- Conclusion

- **Dimensions:** 512
- **Bitwidth:** 4 bits (16 reconstruction levels)
- **Source:** normalized Gaussian vectors, N(0, I) projected to unit sphere
- **Rotation:** Haar-uniform random orthogonal matrix (QR + sign correction)
- **Experiments:** 10 independent trials with seeds 0--9
- **Quantizer:** uniform scalar, nearest-level assignment, range +-4/sqrt(d)

## Research question

How much run-to-run variation is observed when both a normalized Gaussian input
vector and the random rotation seed change at one operating point?

## Motivation

Before exploring the parameter space of bitwidth, dimension, and quantizer
choice, the pipeline must be shown to have predictable behavior under its
random inputs and rotation matrices. This experiment characterizes their
combined run-to-run variability at one operating point; it does not isolate
rotation-seed sensitivity.

## Experimental design

Each trial generates a fresh 512-dimensional normalized Gaussian vector and a
rotation matrix seeded by the trial index. The vector is rotated, uniformly
quantized to 4 bits per coordinate, reconstructed, and renormalized. Cosine
similarity and MSE between the original and reconstructed normalized vectors
are reported, along with codebook utilization.

## Results

Across 10 independent trials with different random seeds:

| Metric | Mean | Std | 95% CI |
|--------|------|-----|--------|
| Cosine similarity | 0.9882 | 0.0004 | [0.9879, 0.9884] |
| MSE | 4.63e-05 | 1.47e-06 | [4.52e-05, 4.73e-05] |
| Unique codes (of 16) | 12.4 | 0.84 | [11.8, 13.0] |

## Figure guide

### Figure 1: Reconstruction quality (figure_01_reconstruction_quality.png)

Shows histograms of cosine similarity and MSE across the 10 trials. The observed
ranges are narrow, but multiple trials lie more than one sample standard
deviation from the corresponding mean.

### Figure 2: Code utilization (figure_02_code_utilization.png)

Shows the number of unique quantization codes produced by each trial. Values
range from 11 to 14 out of 16 possible levels. Every trial uses a majority of
the available codebook.

### Figure 3: Utilization vs quality (figure_03_utilization_vs_quality.png)

Plots reconstruction quality against code utilization. No systematic
relationship is visible: the pipeline produces consistent quality regardless
of small variations in code usage.

## Interpretation

The combined run-to-run variation is small in this sample. Cosine similarity
spans 0.00099 across 10 trials; the largest absolute MSE deviation from the
mean is approximately 4.6% of the mean. The MSE sample standard deviation
(1.47e-06) is approximately 3.2% of the mean (4.63e-05). Because each trial
uses a different input vector as well as a different rotation seed, these
statistics cannot be attributed to the seed alone.

Per-vector code utilization ranges from 11 to 14 of 16 reconstruction levels.
The unused levels reflect the fact that a uniform quantizer on
approximately Gaussian coordinates cannot populate extreme bins equally with
finite samples. This is expected behavior, not a pipeline defect.

## Robustness

The experiment establishes low combined trial variability at one operating
point (512 dimensions, 4 bits, Gaussian source). It does not characterize seed
sensitivity separately from input-vector variation or as a function of
dimension, bitwidth, or source distribution.

## Relation to theory

Normalized Gaussian vectors are rotationally invariant. Their individual
coordinate marginals follow the finite-dimensional sphere law, which is close
to Gaussian with variance 1/d at d = 512, although coordinates within a vector
are dependent. The narrow observed metric ranges are compatible with this
model, but the design cannot compare input and rotation contributions.

## Limitations

- Only 10 trials; not sufficient for a precise variance estimate at extreme
  quantiles.
- Single operating point (512d, 4-bit, Gaussian source). Does not demonstrate
  seed stability for sparse, structured, or real embedding distributions.
- Does not separate rotation-seed variation from input-vector variation.
- Only one bitwidth tested; does not establish whether seed sensitivity
  changes with rate.

## Conclusion

For normalized Gaussian vectors at 512 dimensions and 4 bits per coordinate,
the 10 trials show small combined variation in reconstruction metrics and use
11--14 codes per vector. Because the experiment changes the input and rotation
together, it does not establish rotation-seed stability or justify extending a
single-seed conclusion to other sources, dimensions, or rates.

*Generated on 2026-08-07. Reproducible via `uv run experiments/01_rotation_analysis.py`.*
