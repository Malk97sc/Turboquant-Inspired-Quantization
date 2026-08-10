# Phase 9 -- Controlled Component Reproduction

## Research Question

Across Gaussian, sparse, and real SIFT inputs, which implemented TurboQuant
components materially change measured reconstruction quality, code-distribution
behavior, and norm preservation: quantizer choice, rotation, held-out
calibration, or per-vector unit renormalization?

## Experimental Setup

- 396 summarized conditions and 1,980 raw observations
- datasets: normalized Gaussian, normalized sparse, real SIFT
- synthetic dimensions `64, 128, 256, 512, 768`
- real SIFT dimension `128`
- bitwidths `1, 2, 3, 4, 6, 8`
- seeds `40, 41, 42, 43, 44`
- 2,048 evaluation vectors per run
- 512 calibration vectors for held-out calibration
- methods:
  - `uniform_rotated`
  - `gaussian_lloyd_max_rotated`
  - `spherical_no_rotation`
  - `spherical_rotated`
  - `spherical_calibrated`
  - `spherical_unit_renorm`

## Figure Inventory

The run contains 44 stored figures:

- `figures/gaussian_{64,128,256,512,768}d/figure_{01_normalized_mse,02_cosine_similarity,03_code_entropy,04_norm_error}.png`
- `figures/sparse_{64,128,256,512,768}d/figure_{01_normalized_mse,02_cosine_similarity,03_code_entropy,04_norm_error}.png`
- `figures/real_sift_base_fvecs_128d/figure_{01_normalized_mse,02_cosine_similarity,03_code_entropy,04_norm_error}.png`

These figures share the same axes and method legend within each metric family,
so the detailed interpretation below is organized by figure family rather than
repeating identical axis explanations for each of the 11 condition directories.

## Key Findings

- On real SIFT, Gaussian Lloyd-Max reduces normalized MSE over rotated uniform
  by 29.0x, 5.3x, 3.0x, and 2.3x at 1, 2, 3, and 4 bits; by 8 bits the two are
  effectively tied, and uniform is 1.4% lower in this implementation.
- Rotated spherical and rotated Gaussian Lloyd-Max quantization are numerically
  close across 66 matched conditions: signed mean relative normalized-MSE
  difference `-0.054%`, mean absolute difference `0.074%`, condition range
  `-0.65%` to `+0.47%`.
- Removing rotation is neutral within about 1% for the tested isotropic
  Gaussian source, strongly harmful for the tested sparse source, and measurably
  harmful on real SIFT.
- Held-out calibration changes normalized MSE by only 0.026% on average
  (`calibrated / rotated = 0.99974` mean ratio), while unit renormalization
  harms MSE at 1--2 bits, is mixed at 3 bits, and helps consistently from
  4 bits upward.

## Representative SIFT Results

| Bits | Method | Normalized MSE | Cosine | Code entropy (bits) | Mean absolute norm error |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Uniform rotated | 10.630122 | 0.796235 | 0.999130 | 3.000000 |
| 1 | Gaussian Lloyd-Max rotated | 0.366012 | 0.796235 | 0.999130 | 0.202332 |
| 1 | Spherical no rotation | 0.692148 | 0.592229 | 0.778826 | 0.200689 |
| 1 | Spherical rotated | 0.366020 | 0.796235 | 0.999130 | 0.200689 |
| 2 | Uniform rotated | 0.638311 | 0.819495 | 1.066212 | 0.375652 |
| 2 | Gaussian Lloyd-Max rotated | 0.120022 | 0.938448 | 1.907242 | 0.063749 |
| 2 | Spherical no rotation | 0.230280 | 0.880201 | 1.441693 | 0.190621 |
| 2 | Spherical rotated | 0.120030 | 0.938443 | 1.908409 | 0.064769 |
| 4 | Uniform rotated | 0.023738 | 0.988420 | 2.965965 | 0.014651 |
| 4 | Gaussian Lloyd-Max rotated | 0.010259 | 0.994955 | 3.727309 | 0.012181 |
| 4 | Spherical no rotation | 0.012581 | 0.994199 | 2.754086 | 0.024615 |
| 4 | Spherical rotated | 0.010306 | 0.994931 | 3.732698 | 0.012368 |
| 8 | Uniform rotated | 0.000110 | 0.999947 | 7.034734 | 0.000884 |
| 8 | Gaussian Lloyd-Max rotated | 0.000111 | 0.999946 | 7.034771 | 0.000897 |
| 8 | Spherical no rotation | 0.000116 | 0.999943 | 5.267151 | 0.001316 |
| 8 | Spherical rotated | 0.000111 | 0.999946 | 7.034772 | 0.000897 |

## Figure-by-Figure Interpretation

### Figure Family: `figure_01_normalized_mse.png`

![Normalized MSE versus bits per dimension for the real SIFT condition.](figures/real_sift_base_fvecs_128d/figure_01_normalized_mse.png)

These figures measure normalized MSE. The x-axis is bits per dimension, and
the y-axis is normalized MSE on a log scale. Each line is one of the six
implemented pipelines. Across all conditions, error decreases as rate
increases. The dominant separation is between the fixed-range rotated uniform
baseline and the non-uniform quantizers at low rates. The Gaussian and
spherical rotated curves are nearly indistinguishable by eye, which matches the
sub-1% numerical differences in the summary statistics. The effect of removing
rotation depends on the source: it is almost neutral for Gaussian inputs,
strongly harmful for sparse inputs, and measurably harmful on real SIFT. The
figure supports a component ranking inside the tested source and rate regimes.
It does not establish that the same ranking holds for every source family or
for an optimized unrotated baseline.

### Figure Family: `figure_02_cosine_similarity.png`

![Cosine similarity versus bits per dimension for the real SIFT condition.](figures/real_sift_base_fvecs_128d/figure_02_cosine_similarity.png)

These figures measure mean cosine similarity. The x-axis is bits per dimension,
and the y-axis is cosine similarity. Each line is one method. Cosine similarity
improves monotonically with rate for all pipelines. At low rates, the large
normalized-MSE penalties from no-rotation sparse or SIFT conditions are paired
with visibly worse cosine similarity, while the rotated non-uniform methods
recover substantially higher directional fidelity. Unit renormalization largely
tracks the cosine of `spherical_rotated`, showing that forcing unit norm does
not materially change direction in these runs even when it changes MSE. The
figure supports statements about angular reconstruction only. It does not by
itself establish downstream retrieval quality.

### Figure Family: `figure_03_code_entropy.png`

![Code entropy versus bits per dimension for the sparse 768-dimensional condition.](figures/sparse_768d/figure_03_code_entropy.png)

These figures measure code entropy in bits. The x-axis is bits per dimension,
and the y-axis is empirical code entropy. Each line is one method. For Gaussian
and rotated sparse conditions, entropy tracks the nominal bit budget closely,
showing broad use of the available scalar levels. The clearest contrast is the
unrotated sparse family: at `d=768`, `spherical_no_rotation` yields only
0.131 bits at 1 bit, 0.323 bits at 4 bits, and 0.435 bits at 8 bits, while the
rotated version stays near the nominal budget. Real SIFT shows the same
qualitative pattern, though less severely. The figure supports the claim that
rotation changes how effectively the available scalar alphabet is used. It does
not establish that higher entropy alone causes lower reconstruction error.

### Figure Family: `figure_04_norm_error.png`

![Mean absolute norm error versus bits per dimension for the real SIFT condition.](figures/real_sift_base_fvecs_128d/figure_04_norm_error.png)

These figures measure mean absolute norm error. The x-axis is bits per
dimension, and the y-axis is mean absolute norm error on a log scale. Each line
is one method. The most distinctive curve is `spherical_unit_renorm`, which
collapses norm error to numerical zero at every rate by construction. Rotated
uniform has very large norm error at low rates, while the rotated non-uniform
methods are substantially better. Held-out calibration sits almost on top of
`spherical_rotated`, confirming that its effect is small in this sweep. The
figure supports a norm-preservation comparison. It does not imply that the
smallest norm error also gives the best MSE.

## Quantitative Interpretation

The experiment identifies a clear ordering of effect sizes. The biggest low-rate
change comes from moving off the fixed-range uniform baseline. On real SIFT,
`uniform_rotated / gaussian_lloyd_max_rotated` normalized-MSE ratios are
29.0x, 5.3x, 3.0x, and 2.3x at 1, 2, 3, and 4 bits. The next-largest effect is
rotation for the tested sparse source: `spherical_no_rotation / spherical_rotated`
mean normalized-MSE ratios are 3.6x at 1 bit, 30.9x at 4 bits, and 1605x at
8 bits when averaged over dimensions. By contrast, `spherical_rotated` versus
`gaussian_lloyd_max_rotated` is a small residual effect, and held-out
calibration is smaller still. Unit renormalization gives a different tradeoff:
it reduces norm error to zero, but its mean normalized-MSE ratio relative to
`spherical_rotated` is 1.112 at 1 bit, 1.026 at 2 bits, 0.998 at 3 bits,
0.989 at 4 bits, 0.992 at 6 bits, and 0.989 at 8 bits.

## Comparison to Baselines

- Relative to `uniform_rotated`, Gaussian Lloyd-Max and spherical rotated are
  the dominant low-rate improvements.
- Relative to `spherical_rotated`, removing rotation is the decisive negative
  ablation for sparse and real-SIFT inputs, but not for the tested Gaussian
  source.
- Relative to `gaussian_lloyd_max_rotated`, `spherical_rotated` is numerically
  close rather than exactly identical.
- Relative to `spherical_rotated`, `spherical_calibrated` changes very little,
  while `spherical_unit_renorm` trades MSE for exact norm preservation at low
  rates.

## Limitations

- This is a component reproduction, not a full paper reproduction.
- The uniform baseline uses the repository’s fixed `+-4/sqrt(d)` range, not a
  rate-optimized unrotated clipping rule.
- Component latency in this run is not comparable with Phase 8 end-to-end
  retrieval latency.
- The conclusions apply only to the implemented methods, tested datasets, and
  measured dimension/rate ranges.

## Conclusion

Phase 9 establishes that the largest measured quality differences come from
matching the scalar quantizer to the source and from rotating the tested sparse
or real-SIFT inputs before quantization. It also establishes that spherical and
Gaussian rotated codebooks are extremely close in mean reconstruction quality,
and that held-out global calibration adds little average separation. The phase
does not establish full reproduction of the TurboQuant paper, universal rotation
benefit, or superiority outside the implemented component set and tested
protocols.
