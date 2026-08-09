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

### Figure 1 -- Reconstruction trends

![Cosine similarity, MSE, and relative L2 error versus bitwidth.](figures/figure_01_reconstruction_trends.png)

**What to look at.** All three panels use bitwidth on the x-axis. The y-axes
report cosine similarity, MSE on a log scale, and relative L2 error.

**Observed pattern.** Cosine similarity rises monotonically from about `0.819`
at 2 bits to essentially `1.0` at 8 bits. MSE and relative L2 error both fall
smoothly as rate increases, with the MSE curve appearing close to linear on the
log scale.

**Interpretation.** The implemented fixed-range uniform quantizer exhibits the
expected rate-distortion trend: each added bit produces a substantial reduction
in distortion throughout the measured range.

### Figure 2 -- Quality versus utilization

![Cosine similarity and code utilization versus bitwidth.](figures/figure_02_quality_vs_utilization.png)

**What to look at.** The left panel plots cosine similarity against bitwidth.
The right panel plots mean per-vector code utilization against bitwidth, with
error bars showing variation across vectors.

**Observed pattern.** Quality improves steadily with bitwidth, while the
fraction of active levels drops from nearly full occupancy at 2 bits to about
`0.65` at 8 bits.

**Interpretation.** Higher rates improve fidelity, but a uniform codebook spends
more of its extreme levels on regions that the approximately Gaussian
coordinates rarely occupy.

**Caveat.** Utilization here is measured within one 1536-coordinate vector, not
as global occupancy across the full 1000-vector dataset.

### Figure 3 -- MSE decay

![Mean squared error versus bitwidth on a logarithmic scale.](figures/figure_03_mse_decay.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is MSE on a log
scale.

**Observed pattern.** The curve descends by roughly a constant factor per added
bit, with no clear floor reached by 8 bits.

**Interpretation.** Over this range, the measured behavior is consistent with
approximately exponential rate-distortion decay for the fixed-range uniform
baseline.

**Caveat.** This is a single-seed Gaussian-source sweep; other sources or range
choices may bend the curve differently.

### Figure 4 -- Compression ratio

![Nominal compression ratio versus bitwidth.](figures/figure_04_compression_ratio.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is nominal payload
compression ratio relative to FP32 storage.

**Observed pattern.** The ratio falls linearly from `16x` at 2 bits to `4x` at
8 bits, exactly reflecting the larger number of stored bits per coordinate.

**Interpretation.** Better reconstruction quality is purchased by a linear loss
of nominal compression. This figure characterizes the logical payload tradeoff,
not packed physical bytes.

**Caveat.** Physical storage overhead is measured separately in Phase 6.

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
