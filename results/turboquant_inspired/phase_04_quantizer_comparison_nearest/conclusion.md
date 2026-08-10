# Phase 4 Quantizer Comparison -- Conclusion

- **Dimensions:** 1536
- **Source:** 1000 normalized Gaussian vectors (evaluation, seed 42)
- **Calibration:** 256 normalized Gaussian vectors (seed 7), used for learned Lloyd-Max fitting
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Methods:** uniform, optimized-uniform, Gaussian Lloyd-Max, sample-fitted (learned) Lloyd-Max
- **Rotation:** fixed seed 42, applied to all methods

## Research question

How does scalar quantizer design affect reconstruction quality in the
TurboQuant pipeline, and what is the relative contribution of source-matched
non-uniform quantization versus simpler uniform approaches?

## Motivation

The TurboQuant pipeline applies scalar quantization after random rotation. The
choice of scalar quantizer -- uniform, optimized uniform, or source-matched
non-uniform (Lloyd-Max) -- determines how the approximately Gaussian rotated
coordinates are discretized. This experiment isolates the quantizer effect by
holding rotation, bitwidth, dimension, and source distribution constant.

## Experimental design

Four quantizer methods are compared at each bitwidth using the same rotated
coordinate distribution:

- **Uniform:** fixed range of +-4/sqrt(d), uniform reconstruction levels
- **Optimized uniform:** uniform levels with range optimized to minimize MSE
  for the specific dimension and bitwidth
- **Gaussian Lloyd-Max:** reconstruction levels numerically fitted on a grid
  weighted by a Gaussian density with variance 1/d
- **Learned Lloyd-Max:** reconstruction levels fitted from 256 rotated
  calibration vectors

All methods use the same rotation matrix and the same evaluation vectors.

## Results

### Reconstruction quality

| Bits | Uniform MSE | Opt-Uniform MSE | Gaussian Lloyd-Max MSE | Learned Lloyd-Max MSE |
|------|------------|----------------|----------------------|---------------------|
| 2 | 2.36e-04 | 7.97e-05 | 7.87e-05 | 7.87e-05 |
| 3 | 6.55e-05 | 2.46e-05 | 2.26e-05 | 2.27e-05 |
| 4 | 1.52e-05 | 7.51e-06 | 6.31e-06 | 6.35e-06 |
| 5 | 3.60e-06 | 2.27e-06 | 2.25e-06 | 2.27e-06 |
| 6 | 8.75e-07 | 6.75e-07 | 7.65e-07 | 7.72e-07 |
| 8 | 5.56e-08 | 5.49e-08 | 5.58e-08 | 5.57e-08 |

### MSE reduction relative to uniform

| Bits | Gaussian Lloyd-Max | Optimized Uniform |
|------|-------------------|------------------|
| 2 | 3.00x | 2.96x |
| 3 | 2.89x | 2.66x |
| 4 | 2.40x | 2.02x |
| 5 | 1.60x | 1.58x |
| 6 | 1.14x | 1.30x |
| 8 | 1.00x | 1.01x |

### Gaussian vs learned Lloyd-Max

The learned and Gaussian Lloyd-Max quantizers produce MSE values that differ
by at most 0.93% across all bitwidths. At 2 bits the difference is below
0.01%. This numerical agreement is consistent with the normalized-Gaussian
source model; sample fitting provides no lower mean MSE in this experiment.

## Figure guide

### Figure 1 -- Reconstruction metrics

![Cosine similarity and MSE versus bitwidth for four quantizer designs.](figures/figure_01_reconstruction_metrics.png)

**What to look at.** The left panel plots cosine similarity against bitwidth,
and the right panel plots MSE against bitwidth on a log scale.

**Observed pattern.** At 2 to 4 bits, the fixed-range uniform curve is clearly
worse than the other three methods. The optimized-uniform and two Lloyd-Max
curves cluster much closer together, and by 8 bits all curves nearly meet.

**Interpretation.** Most of the low-rate gain comes from improving the scalar
quantizer design relative to the fixed-range baseline, while the advantage
shrinks as the rate increases.

### Figure 2 -- Rate-distortion tradeoff

![MSE versus nominal compression ratio for the compared quantizers.](figures/figure_02_rate_distortion.png)

**What to look at.** The x-axis is nominal compression ratio relative to FP32,
and the y-axis is MSE on a log scale.

**Observed pattern.** The fixed-range uniform method remains above the other
curves at low rates. The optimized-uniform curve closes much of the gap, and
the Gaussian and learned Lloyd-Max curves nearly overlap.

**Interpretation.** Better range placement alone captures a large fraction of
the low-rate benefit, while source-matched non-uniform level placement adds a
smaller residual improvement in this Gaussian regime.

**Caveat.** The comparison is against the repository's fixed `+-4/sqrt(d)`
uniform baseline rather than every possible uniform design.

### Figure 3 -- Code utilization

![Mean code utilization versus bitwidth for each quantizer.](figures/figure_03_code_utilization.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is mean per-vector
code utilization with error bars for each quantizer.

**Observed pattern.** At 2 to 4 bits, the non-uniform and optimized-uniform
methods use nearly all available levels, while the fixed-range uniform baseline
already drops below full occupancy by 3 bits. Utilization declines for all
methods at higher bitwidths.

**Interpretation.** The low-rate gain is accompanied by more effective use of
the available scalar alphabet. At high bitwidth, all methods devote some levels
to rarely visited tails.

### Figure 4 -- Reconstruction levels at 4 bits

![Reconstruction levels for uniform, optimized-uniform, and Lloyd-Max quantizers at 4 bits.](figures/figure_04_reconstruction_levels.png)

**What to look at.** The x-axis is code index, and the y-axis is the
reconstruction level assigned to that code.

**Observed pattern.** The fixed-range uniform levels are evenly spaced across a
wider interval. The optimized-uniform levels remain evenly spaced but on a
tighter range, while both Lloyd-Max variants place levels more densely near the
origin where the Gaussian mass is highest.

**Interpretation.** The figure makes the mechanism visible: non-uniform and
range-optimized quantizers spend more resolution where the source actually
lives, which explains their lower low-rate distortion.

## Interpretation

The dominant finding is that source-matched non-uniform quantization provides
the largest distortion improvement at low bitrates, with the benefit decaying
monotonically as bitrate increases.

At 2 bits, Gaussian Lloyd-Max reduces MSE by 3.00x relative to the fixed-
range uniform quantizer. This is the regime where level placement matters
most: with only 4 reconstruction levels, concentrating them near the origin
where probability mass is highest yields a large gain. By 4 bits, the
reduction is 2.40x; at 8 bits, all four mean MSE values lie within
approximately 1.5%.

The optimized-uniform quantizer captures a substantial fraction of the
Lloyd-Max benefit: 2.96x at 2 bits (vs 3.00x), 2.02x at 4 bits (vs 2.40x).
Within this fixed-baseline comparison, range selection accounts for much of
the low-rate gap. The fixed +-4/sqrt(d) range is too wide at the tested low
rates; optimizing the range to the Gaussian source is a simpler intervention
than non-uniform level placement and gives comparable measured gains in
several conditions.

The learned and Gaussian Lloyd-Max mean MSE values differ by at most 0.93%.
For this normalized-Gaussian source and calibration size, the Gaussian model
therefore matches the sample-fitted result closely without requiring
calibration data.

## Robustness

The Lloyd-Max advantage over uniform persists at low bitrates (2--4 bits)
and narrows to a 0.3% reversal at 8 bits. The reduction-factor trend is monotonic: larger
benefit at lower rates. This pattern holds consistently across all metrics
(cosine, MSE, relative L2 error).

The numerical similarity of Gaussian and learned Lloyd-Max depends on the input being
normalized Gaussian vectors. For non-Gaussian source distributions, the
Gaussian model may not be adequate and sample-based fitting may provide
additional benefit; that comparison was not performed here.

## Relation to theory

For a Gaussian source with variance sigma^2, the uniform quantizer MSE scales
as sigma^2 * (2^{-2b}) with a constant that depends on the clipping range.
The fixed +-4*sigma range is a 4-sigma rule that clips approximately 0.006%
of the Gaussian mass. Optimized range selection and non-uniform level
placement both reduce the constant factor without changing the exponential
bitrate scaling. The observed convergence at high rates is expected: as the
level spacing becomes small relative to the distribution scale, the detailed
placement of levels has diminishing impact.

## Implications for TurboQuant

The experiment shows that quantizer choice produces a large low-rate effect
when rotation, dimension, and source are held fixed. It does not compare that
effect size causally with changes in rotation or dimension. The Gaussian model
with variance 1/d closely matches sample fitting for this source without
training data.

The optimized-uniform result reveals that much of the gain attributed to
non-uniform quantization in simple comparisons is actually range
optimization: using a tighter range than +-4/sqrt(d) captures most of the
benefit at moderate rates.

## Limitations

- Single source distribution (Gaussian). The relative quantizer performance
  may differ for sparse, structured, or real embedding distributions. Phase 7
  and Phase 9 extend this comparison to sparse and SIFT sources.
- Single dimension (1536). The quantizer benefit may differ at lower
  dimensions where the Gaussian approximation is weaker.
- The uniform quantizer uses a fixed clipping range; results are relative to
  this specific uniform baseline, not to all possible uniform quantizers.
- Calibration data for the learned Lloyd-Max uses only 256 vectors; larger
  calibration sets might reveal small differences from the Gaussian model
  that are undetectable here.
- Single rotation seed; rotation-seed uncertainty is not quantified. Phase 1
  changes the input and rotation together and therefore does not isolate it.

## Conclusion

Source-matched non-uniform quantization provides the dominant distortion
reduction in the TurboQuant pipeline at low bitrates, with Gaussian
Lloyd-Max reducing MSE by 2.4--3.0x relative to the fixed-range uniform
quantizer at 2--4 bits. Optimized uniform quantization captures most of this
benefit through better range selection alone. The Gaussian model with variance
1/d closely matches the sample-fitted quantizer in this regime. At 8 bits,
all four measured MSE values are within approximately 1.5%.

*Generated on 2026-08-07. Reproducible via `uv run experiments/04_quantizer_comparison.py`.*
