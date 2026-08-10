# Phase 7 TurboQuant Component Study -- Conclusion

- **Dimensions:** 128, 256, 512, 768, 1024, 1536
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Sources:** Gaussian and sparse (sqrt(d) active coordinates), 1000 vectors per condition
- **Calibration:** 256 vectors for norm scale estimation
- **Methods:** uniform, Lloyd-Max (Gaussian-fitted), TurboQuant (spherical-density), TurboQuant+ (calibrated)
- **Rotation:** fixed seed 42, applied to all methods
- **Metrics:** MSE, cosine similarity, reconstruction norm

## Research question

How do the implemented TurboQuant-inspired spherical-density and calibration
components compare to a simple Gaussian Lloyd-Max quantizer and a uniform
baseline, across bitwidths, dimensions, and source distributions?

## Motivation

The TurboQuant paper proposes a specific scalar quantizer -- the spherical-
density quantizer -- designed for the coordinate distribution induced by
random rotation. An additional calibration step (TurboQuant+) estimates a
global norm scale from a held-out set to correct norm shrinkage.

This experiment tests whether these components provide measurable benefit
over a simpler alternative: a Gaussian Lloyd-Max quantizer fitted to the
theoretical N(0, 1/d) distribution. If the rotary preprocessing already
produces approximately Gaussian coordinates, the spherical-density quantizer
should be nearly identical to the Gaussian Lloyd-Max. If norm shrinkage is
small and consistent, the calibration step should have negligible effect.

## Experimental design

Four methods are compared in a fully crossed design (6 dimensions x 6
bitwidths x 2 source distributions):

- **Uniform:** fixed-range +-4/sqrt(d) uniform scalar quantizer
- **Lloyd-Max:** Gaussian-fitted non-uniform quantizer with variance 1/d
- **TurboQuant:** spherical-density quantizer using the theoretical
  distribution of rotated uniform-on-sphere coordinates
- **TurboQuant+:** same as TurboQuant with global norm calibration from 256
  held-out vectors

All methods share the same rotation matrix. The same evaluation vectors are
used across all methods at each dimension.

## Results

### Core finding: Lloyd-Max, TurboQuant, and TurboQuant+ are numerically close

Across all dimensions, bitwidths, and source distributions, the mean MSE values
for Lloyd-Max and TurboQuant differ by at most 0.22%. Representative
values (dimension-aggregated, 6000 vectors across d=128--1536) at 4 bits:

| Source | Method | MSE | Cosine |
|--------|--------|-----|--------|
| Gaussian | Uniform | 6.55e-05 | 0.9884 |
| Gaussian | Lloyd-Max | 2.60e-05 | 0.9953 |
| Gaussian | TurboQuant | 2.60e-05 | 0.9953 |
| Gaussian | TurboQuant+ | 2.60e-05 | 0.9953 |
| Sparse | Uniform | 6.56e-05 | 0.9884 |
| Sparse | Lloyd-Max | 2.62e-05 | 0.9953 |
| Sparse | TurboQuant | 2.61e-05 | 0.9953 |
| Sparse | TurboQuant+ | 2.61e-05 | 0.9953 |

Across all 72 conditions (6 dimensions x 6 bitwidths x 2 sources), the ratio
of TurboQuant MSE to Lloyd-Max MSE ranges from [1.0000, 1.0021] for Gaussian
and [1.0000, 1.0016] for sparse sources. The mean ratio is 1.0007 (Gaussian)
and 1.0006 (sparse). These are small numerical differences in the tested
metrics, not a formal equivalence result.

### Lloyd-Max vs uniform: the quantizer effect

The dominant effect is between uniform and the non-uniform methods, not among
the non-uniform methods themselves. Dimension-aggregated ratios (across
d=128--1536):

| Bits | Lloyd-Max MSE / Uniform MSE |
|------|---------------------------|
| 2 | 0.184 (5.43x reduction) |
| 3 | 0.314 (3.19x reduction) |
| 4 | 0.397 (2.52x reduction) |
| 5 | 0.568 (1.76x reduction) |
| 6 | 0.833 (1.20x reduction) |
| 8 | 0.997 (1.00x reduction) |

For reference, at d=1536 alone (Phase 4), the ratios are 3.00x, 2.89x, 2.40x,
1.60x, 1.14x, and 1.00x. The larger factors here reflect that lower dimensions
contribute higher aggregate MSE where the non-uniform advantage is more
pronounced.

The benefit is largest at low bitrates and narrows to less than 1% at 8 bits.
This agrees with Phase 4's measured pattern that source-matched non-uniform quantization is
the primary performance lever, and extends it to sparse sources and the
TurboQuant-specific quantizer designs.

### Norm calibration: negligible effect

The TurboQuant+ global norm scale factors (estimated from 256 calibration
vectors) cluster tightly around 1.0. Across all dimensions and bitwidths:

- Gaussian source: mean scale 0.9992, range [0.9970, 1.0020]
- Sparse source: mean scale 0.9992, range [0.9977, 1.0017]

The largest deviation from unity is 0.3%. This means the decoded vectors
already have approximately correct norm without calibration, and the
calibration step adjusts decoded values by at most 0.3%. Across individual
conditions, TurboQuant+ / TurboQuant mean-MSE ratios range from 0.9980 to
1.0001, so the largest measured reduction is 0.20% and the largest increase
is 0.01%.

### Source distribution: minor effect on non-uniform quantizers

The sparse and Gaussian aggregate mean MSE values differ by less than 0.5%
for the non-uniform methods at 2--6 bits and by approximately 3.3% at 8 bits.
This is consistent with rotation reducing source differences for the tested
synthetic families, while the high-rate result prevents an all-rates
less-than-1% claim.

## Figure guide

### Figure 1 -- Reconstruction MSE

![Mean reconstruction MSE versus bitwidth for Gaussian and sparse sources.](figures/figure_01_mse.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is MSE on a log
scale. The left panel aggregates Gaussian-source results, and the right panel
aggregates sparse-source results.

**Observed pattern.** In both panels, the uniform curve sits visibly above the
three non-uniform curves at low rates. The Lloyd-Max, TurboQuant, and
TurboQuant+ curves are almost indistinguishable by eye and converge with the
uniform curve as the rate approaches 8 bits.

**Interpretation.** The dominant effect in this sweep is the move from a
fixed-range uniform baseline to a source-matched non-uniform quantizer, not the
choice between Gaussian and spherical weighting.

### Figure 2 -- Cosine similarity

![Mean cosine similarity versus bitwidth for Gaussian and sparse sources.](figures/figure_02_cosine_similarity.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is cosine
similarity, again with separate Gaussian and sparse panels.

**Observed pattern.** The uniform method is lower at 2 to 4 bits, while the
three non-uniform methods cluster together near the top of the plot. By 5 bits
and above, all methods approach `1.0`.

**Interpretation.** The same hierarchy seen in MSE is also visible in
directional fidelity: non-uniform quantization captures the meaningful gain,
while the TurboQuant-specific variants add little separation on this metric.

### Figure 3 -- MSE gain over uniform

![Uniform-MSE-to-method-MSE ratio versus bitwidth for Gaussian and sparse sources.](figures/figure_03_mse_gain.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is the aggregated
ratio `uniform MSE / method MSE`, so larger values mean larger improvement over
the uniform baseline.

**Observed pattern.** The gain peaks around `5.4x` at 2 bits for both sources,
then shrinks steadily with bitrate until all non-uniform methods sit near `1x`
at 8 bits.

**Interpretation.** The figure quantifies that most of the benefit lives in the
low-rate regime, where source-matched level placement matters most.

**Caveat.** This is aggregated over dimensions and therefore should not be read
as a dimension-specific statement.

### Figure 4 -- Reconstruction norm

![Mean reconstruction norm versus bitwidth for Gaussian and sparse sources.](figures/figure_04_reconstruction_norm.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is the mean norm of
the reconstructed vectors. The dashed horizontal line marks the target norm of
`1.0`.

**Observed pattern.** At 2 bits, the uniform baseline overshoots strongly to
about `1.37`, while the non-uniform methods undershoot mildly near `0.94`.
All curves move rapidly toward the target line as the rate increases.

**Interpretation.** The non-uniform methods already reconstruct norms fairly
well before calibration, which explains why the TurboQuant+ correction changes
mean MSE only slightly in this sweep.

**Caveat.** The calibration factor is chosen to reduce reconstruction error, not
to force the plotted mean norm to equal exactly `1.0`.

## Interpretation

The central observation is that the spherical-density and Gaussian Lloyd-Max
quantizers produce mean MSE values within 0.22% across the 72-condition sweep.
The calibrated variant changes mean MSE by at most 0.20% relative to the
uncalibrated spherical quantizer. No material mean-MSE advantage for the
spherical density or calibration is observed in this regime.

Implementation context provides a plausible explanation. Both quantizers use
`LloydMaxQuantizer._fit_weighted()` with the same grid, iteration limit, and
tolerance. The Gaussian path weights the grid by an N(0,1/d) density; the
spherical path weights it by the exact one-coordinate density of a uniform
unit-sphere point. Those densities are close at the tested dimensions, and the
shared optimizer produces close reconstruction levels. This implementation
fact and the measured agreement do not establish universal algorithmic
equivalence.

The calibration factor is the held-out least-squares scalar minimizing
reconstruction error, not a direct constraint on mean norm. At the tested
dimensions, it stays within 0.3% of unity and changes aggregate MSE by at most
0.20%. It produces small improvements in some conditions and small increases
in others.

The measured gap between fixed-range uniform and either non-uniform quantizer
is much larger than the measured differences among the non-uniform variants.
Within this synthetic, single-rotation-seed regime, Gaussian Lloyd-Max closely
matches the spherical-density quantizer.

## Relation to theory

The numerical similarity of spherical-density and Gaussian Lloyd-Max
quantizers is compatible with the fact that, as dimension increases, the
marginal distribution of a random point on the unit sphere approaches
N(0, 1/d). The spherical-density quantizer uses the exact one-coordinate
sphere density, while Gaussian Lloyd-Max uses its Gaussian approximation. The
experiment measures small but nonzero MSE differences over d=128--1536; it
does not establish an asymptotic threshold at d >= 128.

The near-unity fitted scale is compatible with a well-matched symmetric
quantizer. This experiment does not estimate an asymptotic rate for the scale
or norm error.

## Robustness

The Lloyd-Max/TurboQuant numerical closeness persists across all tested
dimensions, bitwidths, and both synthetic sources. Source effects are small at
2--6 bits but remain measurable at 8 bits.

The norm calibration null result is also consistent: the scale factor never
deviates from 1.0 by more than 0.3% in any tested condition.

## Implications for TurboQuant

The experiment suggests that the TurboQuant paper's contributions can be
usefully decomposed:

- **Rotation** produces a large reconstruction benefit for the specified
  sparse source under the fixed quantizer (Phase 5b).
- **The specific quantizer design** (spherical-density vs Gaussian Lloyd-Max)
  has no material mean-MSE advantage here: a Gaussian model is numerically close.
- **Norm calibration** has negligible average effect: the reconstruction norm
  is already close to correct without it.

In other words, the implemented rotation-assisted scalar quantization pipeline
achieves its reconstruction quality through the combination of random rotation
and scalar quantization. The tested spherical-density and calibration variants
do not improve mean MSE materially over Gaussian Lloyd-Max in this evaluation
regime.

## Limitations

- The experiment uses normalized synthetic vectors and a fixed rotation seed.
  The TurboQuant/Lloyd-Max numerical closeness may not hold for all real embedding
  distributions, particularly if the coordinate distribution after rotation
  deviates substantially from Gaussian.
- The norm calibration effect is measured as an average over many vectors.
  Individual vectors may benefit more from calibration, but the experiment
  design measures aggregate metrics.
- The experiment does not measure downstream retrieval quality; the small
  differences between non-uniform quantizers, while negligible for MSE, could
  in principle affect nearest-neighbor ranking. However, Phase 9's component
  reproduction on SIFT data shows a similar average pattern, with individual
  spherical/Gaussian differences up to 0.65%.
- Single rotation seed: Phase 1 does not isolate rotation-seed sensitivity,
  so seed uncertainty remains unquantified in this experiment.

## Evidence map

| Finding | Evidence | Confidence |
|---------|----------|------------|
| Non-uniform >> uniform at low rates | MSE ratios: 2.4--5.4x at 2--4 bits | Strong |
| Lloyd-Max close to TurboQuant | TQ/Lloyd MSE ratio 1.000--1.0022 across 72 conditions | Strong within tested regime |
| TurboQuant+ close to TurboQuant | TQ+/TQ MSE ratio 0.9980--1.0001; norm scale 0.997--1.002 | Strong within tested regime |
| Quantizer benefit decays with rate | Ratios approach 1.0 at 8 bits across all methods | Strong |
| Small source effect after rotation | Gaussian vs sparse MSE difference <0.5% at 2--6 bits and about 3.3% at 8 bits | Moderate |

## Conclusion

The TurboQuant component comparison shows that the specific spherical-density
quantizer and global norm calibration provide no material mean-MSE advantage over a
simple Gaussian Lloyd-Max quantizer in this implementation. Across 72
experimental conditions spanning dimensions, bitwidths, and source
distributions, Lloyd-Max and TurboQuant differ by at most 0.22%, while
calibration changes TurboQuant MSE by at most 0.20%. The largest measured factor is the
choice of non-uniform quantization over uniform baseline, which reduces MSE
by 2.4--5.4x at low bitrates. Norm calibration produces scale factors within
0.3% of unity and has negligible effect on MSE.

The practical interpretation is that the measured reconstruction quality is
consistent with contributions from random rotation for the tested sparse
source and source-matched non-uniform quantization. The TurboQuant-specific
quantizer design adds complexity without material mean-MSE benefit in this
evaluation regime.

*Generated on 2026-08-07. Reproducible via `uv run experiments/09_turboquant_reproduction.py`.*
