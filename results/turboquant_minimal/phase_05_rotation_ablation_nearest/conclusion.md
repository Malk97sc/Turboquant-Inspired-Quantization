# Phase 5 Rotation Ablation -- Conclusion

- **Dimensions:** 128, 256, 512, 768, 1024, 1536
- **Bitwidths:** 2, 3, 4, 5, 6, 8
- **Source:** 1000 sparse normalized vectors per dimension (seed 42)
- **Sparsity model:** sqrt(d) active coordinates with random Gaussian values
- **Methods:** no rotation (quantize directly), random orthogonal rotation (quantize after rotation)
- **Quantizer:** uniform scalar, nearest-level assignment, range +-4/sqrt(d)

## Research question

Does random orthogonal rotation improve reconstruction quality for
non-Gaussian input vectors, and how does the benefit depend on bitwidth
and dimension?

## Motivation

TurboQuant's rotation step is motivated by using random rotation to make many
structured vector sources more amenable to scalar quantization through
approximately spherical coordinate marginals. If the input vectors
are already approximately Gaussian (as with normalized Gaussian vectors), the
rotation should be neutral. For structured inputs, including the sparse source
tested here, rotation may reduce mismatch with a dimension-scaled scalar
quantizer. Other structured or real sources require separate measurement.

This experiment isolates the rotation effect within a fixed quantization
pipeline by comparing reconstruction with and without rotation on a specified
synthetic sparse source.

## Experimental design

Sparse vectors are generated with sqrt(d) non-zero coordinates (e.g., 39
active coordinates at d=1536), each drawn from a standard Gaussian and then
normalized to unit norm. These vectors have highly non-Gaussian coordinate
distributions: most coordinates are exactly zero, and the few non-zeros carry
the entire norm.

The same vectors are quantized with and without prior random rotation, at
each bitwidth and dimension. Reconstruction quality is measured after inverse
rotation and normalization.

## Results

### MSE reduction factor (no_rotation_MSE / rotation_MSE)

Higher values indicate greater benefit from rotation.

| Dim | 2b | 3b | 4b | 5b | 6b | 8b |
|-----|----|----|----|----|----|-----|
| 128 | 2.8x | 3.5x | 6.2x | 17.5x | 63.1x | 956x |
| 256 | 2.9x | 4.1x | 8.6x | 27.2x | 103x | 1523x |
| 512 | 3.0x | 4.7x | 11.4x | 39.0x | 151x | 2260x |
| 768 | 3.1x | 5.1x | 13.1x | 46.5x | 182x | 2672x |
| 1024 | 3.1x | 5.5x | 14.5x | 52.4x | 206x | 3070x |
| 1536 | 3.2x | 5.8x | 16.3x | 59.9x | 237x | 3624x |

### Cosine similarity at 4 bits

| Dim | No Rotation | Rotation | Difference |
|-----|------------|----------|------------|
| 128 | 0.9279 | 0.9884 | +0.0605 |
| 256 | 0.9024 | 0.9884 | +0.0860 |
| 512 | 0.8722 | 0.9884 | +0.1162 |
| 768 | 0.8527 | 0.9884 | +0.1357 |
| 1024 | 0.8369 | 0.9884 | +0.1515 |
| 1536 | 0.8164 | 0.9884 | +0.1720 |

With rotation, cosine similarity returns to the same value (~0.9884)
observed for Gaussian sources at 4 bits (Phase 2, Phase 3). Without
rotation, cosine degrades substantially as dimension increases.

## Figure guide

### Figure 1 -- Bitwidth versus MSE

![MSE versus bitwidth with and without rotation across dimensions.](figures/figure_01_bitwidth_vs_mse.png)

**What to look at.** Each panel fixes one dimension. The x-axis is bitwidth,
and the y-axis is MSE on a log scale for the rotated and unrotated pipelines.

**Observed pattern.** The rotated curves drop steeply as bitwidth increases.
The unrotated curves flatten early and remain orders of magnitude higher,
especially at larger dimensions.

**Interpretation.** For this sparse source and fixed quantizer range, adding
bits is useful only after rotation has redistributed the coordinate energy into
a better-matched marginal distribution.

### Figure 2 -- Bitwidth versus cosine similarity

![Cosine similarity versus bitwidth with and without rotation across dimensions.](figures/figure_02_bitwidth_vs_cosine_similarity.png)

**What to look at.** Each panel fixes one dimension. The x-axis is bitwidth,
and the y-axis is cosine similarity.

**Observed pattern.** The rotated curves move quickly toward `1.0` as rate
increases. The unrotated curves improve at first but plateau well below the
rotated performance, with the plateau worsening at higher dimensions.

**Interpretation.** Rotation is not merely changing the scale of the error; it
is materially improving directional reconstruction for the tested sparse source.

### Figure 3 -- Bitwidth versus relative L2 error

![Relative L2 error versus bitwidth with and without rotation across dimensions.](figures/figure_03_bitwidth_vs_relative_l2_error.png)

**What to look at.** The x-axis is bitwidth, and the y-axis is relative L2
error for each dimension-specific panel.

**Observed pattern.** Rotated error decays strongly with rate, while unrotated
error stays comparatively high and can worsen with dimension.

**Interpretation.** The sparse-source failure mode without rotation is visible
across multiple error metrics, not only MSE.

### Figure 4 -- Rate-distortion comparison

![Rate-distortion curves with and without rotation across dimensions.](figures/figure_04_rate_distortion_comparison.png)

**What to look at.** Each panel fixes a dimension. The x-axis is compression
ratio, and the y-axis is MSE on a log scale.

**Observed pattern.** The rotated curves across dimensions occupy a similar
band, while the unrotated curves drift upward and separate more strongly as
dimension increases.

**Interpretation.** Rotation restores a common, well-behaved rate-distortion
profile across the tested sparse dimensions. Without rotation, the same scalar
quantizer becomes increasingly mismatched as sparsity grows with dimension.

**Caveat.** These differences are specific to the tested `sqrt(d)`-sparse
generator and the fixed `+-4/sqrt(d)` quantizer range.

## Interpretation

Rotation produces a large measured benefit for this sparse source. Without
rotation, the few active coordinates carry all the signal and commonly exceed
the fixed +-4/sqrt(d) range. The comparison therefore measures the combined
effect of redistributing energy and reducing clipping mismatch for this fixed
quantizer. It does not show that every unrotated scalar-quantization design
would behave the same way.

The rotation benefit grows with both dimension and bitwidth:

- **Dimension dependence:** The no-rotation reconstruction degrades as
  dimension increases (cosine at 4 bits drops from 0.928 at d=128 to 0.816
  at d=1536). In the specified source, the active fraction is 1/sqrt(d), making the coordinate
  distribution increasingly sparse in higher dimensions. Rotation
  redistributes this energy across all dimensions, producing approximately
  Gaussian marginals.

- **Bitwidth dependence:** The rotation benefit is larger at higher bitwidths
  because adding bits to this unrotated source does not correct the fixed-range
  mismatch. At d=1536 and 8 bits, the unrotated MSE is 3624x
  larger than the rotated MSE. Without rotation, the quantizer is allocating
  256 levels per coordinate to a distribution where most coordinates are
  constant zero and the active values are frequently clipped.

With rotation, reconstruction metrics are close to the separately measured
Gaussian-source values across the tested dimensions and bitwidths. This is
consistent with rotation reducing source mismatch for the scalar quantizer;
the ablation itself does not test distributional equivalence.

## Robustness

The rotation benefit persists across all tested dimensions (128--1536) and
bitwidths (2--8). The effect is monotonic in both variables. No crossover
point is observed where rotation becomes neutral or harmful for the sparse
source.

The close rotated reconstruction values and the separate Phase 5c entropy
measurements are consistent with rotation making this sparse source better
matched to the fixed quantizer. The single-seed design does not quantify
rotation-seed uncertainty.

## Relation to theory

Over Haar-random rotation draws, a fixed unit vector is uniformly distributed
on the sphere, whose one-coordinate marginal approaches a Gaussian with
variance 1/d as dimension increases. The
sparse vectors lie on the unit sphere, but their distribution is concentrated
on a union of sparse coordinate subspaces rather than being uniform over the
sphere. The random rotation spreads each vector's energy across coordinates;
Phase 5c measures the resulting code-distribution change.

The large measured error without rotation is consistent with applying the
fixed Gaussian-scaled range to a mismatched sparse coordinate distribution.
The experiment does not characterize error under other range choices or
source-adapted quantizers.

## Limitations

- Single sparsity model (sqrt(d) active coordinates). Different sparsity
  patterns (block sparse, power-law, etc.) may show different rotation
  benefits.
- Synthetic sparse source. Real embedding distributions may have different
  structure (correlated dimensions, anisotropic variance, clusters) that
  affects the rotation benefit.
- Single rotation seed. Rotation-seed variation is not isolated by Phase 1
  and is not measured for the sparse source.
- The experiment compares rotation vs no rotation using a uniform quantizer.
  It does not evaluate whether a non-uniform quantizer without rotation could
  partially compensate for the sparse source structure.

## Conclusion

For the tested sqrt(d)-sparse source and fixed +-4/sqrt(d) uniform quantizer,
random orthogonal rotation reduces MSE by factors
ranging from 2.8x (d=128, 2 bits) to 3624x (d=1536, 8 bits). The benefit
increases with both dimension and bitwidth. After rotation, reconstruction
quality is close to the Gaussian baseline across the tested conditions.
Without rotation, adding bits provides little benefit under this fixed-range
design, and reconstruction quality degrades with dimension. The controlled
ablation attributes this measured difference to adding rotation in the
specified pipeline; it does not establish necessity for all non-Gaussian
inputs or for quantizers adapted to the unrotated sparse distribution.

*Generated on 2026-08-07. Reproducible via `uv run experiments/06_rotation_ablation.py`.*
