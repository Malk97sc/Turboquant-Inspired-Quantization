# Phase 2 Bitwidth Study -- Conclusion

- **Dimensions:** 1536
- **Source:** 1000 normalized Gaussian vectors (seed 42)
- **Rotation:** fixed seed 42, single rotation matrix
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Quantizer:** uniform scalar, nearest-level assignment, range +-4/sqrt(d)

## Research question

How does reconstruction quality change with quantization bitrate in the
TurboQuant pipeline at a fixed dimension?

## Motivation

The bitwidth controls both reconstruction fidelity and storage cost. Before
comparing quantizer designs or performing ablations, the baseline
rate-distortion relationship must be characterized. This experiment
establishes the reference curve against which later quantizer comparisons
and component ablations are measured.

## Experimental design

A fixed set of 1000 normalized 1536-dimensional Gaussian vectors is encoded
using the same random rotation matrix at each bitwidth from 2 to 8 bits per
coordinate. Reconstruction quality is measured by cosine similarity, MSE, and
relative L2 error after renormalization of the decoded vectors.

## Results

| Bits | Cosine | MSE | Rel L2 Error | Mean per-vector code util | Nominal ratio vs FP32 |
|------|--------|-----|-------------|-----------|-------------------|
| 2 | 0.8187 | 2.36e-04 | 0.602 | 0.999 | 16.0x |
| 3 | 0.9497 | 6.55e-05 | 0.317 | 0.846 | 10.7x |
| 4 | 0.9884 | 1.52e-05 | 0.153 | 0.840 | 8.0x |
| 5 | 0.9972 | 3.60e-06 | 0.074 | 0.811 | 6.4x |
| 6 | 0.9993 | 8.75e-07 | 0.037 | 0.767 | 5.3x |
| 8 | 0.99996 | 5.56e-08 | 0.009 | 0.652 | 4.0x |

Each additional bit from 2 through 6 reduces MSE by factors between 3.61x and
4.32x. The two-bit step from 6 to 8 bits reduces MSE by 15.74x, also close to
4x per added bit. The measurements do not show a high-rate slowdown or a
numerical-precision floor.

## Figure guide

### Figure 1: Reconstruction trends (figure_01_reconstruction_trends.png)

Three panels showing cosine similarity, MSE, and relative L2 error as
functions of bitwidth. Cosine similarity rises monotonically from 0.819 at
2 bits to 0.99996 at 8 bits. MSE falls by approximately 4x for each added
bit across the tested range; the 6-to-8 step spans two added bits and falls by
15.74x.

### Figure 2: Quality vs utilization (figure_02_quality_vs_utilization.png)

Shows the tradeoff between reconstruction quality and codebook utilization.
Mean per-vector code utilization decreases at higher bitwidths (from near 100%
at 2 bits to 65% at 8 bits). This metric is the fraction of levels touched
within one 1536-coordinate vector; it is not the fraction of levels ever used
across the complete 1000-vector dataset.

### Figure 3: MSE decay (figure_03_mse_decay.png)

Log-scale MSE vs bitwidth. The approximately linear measured trend is
consistent with exponential rate-distortion decay for this fixed-range uniform
quantizer and source.

### Figure 4: Compression ratio (figure_04_compression_ratio.png)

Compression ratio relative to FP32 storage. The ratio decreases from 16x at
2 bits to 4x at 8 bits, reflecting the linear tradeoff between bitwidth and
compression.

## Interpretation

The pipeline exhibits the expected rate-distortion behavior: reconstruction
quality improves systematically with bitrate. The relationship is smooth and
monotonic across the tested range.

At 5 bits, the measured cosine is 0.9972 and the nominal payload ratio to FP32
is 6.4x. Moving to 8 bits changes cosine to 0.99996 while increasing nominal
payload size by 60%. Selecting either point requires an application-specific
quality criterion; this experiment does not define an optimum.

At 2 bits the measured cosine is 0.819 and MSE is 2.36e-04; at 3 bits cosine
is 0.950. The experiment does not evaluate application acceptability or
retrieval at these operating points. Phases 4 and 7 compare alternative
quantizers using reconstruction metrics.

The declining code utilization at higher bitwidths is predictable: when
quantizing approximately Gaussian coordinates, the outermost bins receive
fewer samples. For the uniform quantizer at 8 bits, a vector uses 65% of
levels on average. This per-vector occupancy pattern motivates the non-uniform
quantizers evaluated in later phases.

## Relation to theory

Under the Gaussian source model with variance 1/d, uniform quantization MSE
scales approximately as (range^2) / (12 * 2^{2b}). The observed
approximately exponential decay matches this scaling. The deviation from
perfect 4x per bit is expected because the effective range of the rotated
coordinates is not exactly the fixed +-4/sqrt(d) clip region.

## Limitations

- Single dimension (1536); rate-distortion behavior may differ at lower
  dimensions where the Gaussian approximation is weaker.
- Single source distribution (Gaussian). Structured or real embeddings may
  show different rate-distortion scaling, particularly if coordinate
  distributions are non-Gaussian.
- The uniform quantizer uses a fixed clipping range. An optimized range
  would improve results at low bitrates, as Phase 4 demonstrates.
- Single rotation seed; does not characterize rotation-dependent variance in
  the rate-distortion curve.

## Conclusion

The TurboQuant pipeline with uniform quantization exhibits a smooth,
monotonic rate-distortion tradeoff at 1536 dimensions. MSE follows an
approximately exponential decline with bitrate in the tested range. The
decline in code utilization at higher rates is a consequence of uniform
quantization on an approximately Gaussian source and motivates the
non-uniform quantizer comparison in Phase 4. Reported compression ratios in
this phase are nominal payload ratios; Phase 6 measures packed physical bytes.

*Generated on 2026-08-07. Reproducible via `uv run experiments/02_bitwidth_study.py`.*
