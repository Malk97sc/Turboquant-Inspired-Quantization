# Cross-Experiment Synthesis

> Fidelity boundary: the paper's QJL residual stage and unbiased
> inner-product estimator are not implemented. Retrieval evidence below is for
> the repository's stage-1-only TurboQuant-inspired codec.

This document synthesizes findings across all 11 experiments to answer the
project's primary research question:

> How do TurboQuant's rotation, scalar quantization, and calibration
> mechanisms affect distortion, compression, and vector-search performance
> across different data distributions, dimensionalities, and bitrates?

---

## A. Rotation

**Question:** Does random orthogonal rotation improve quantization behavior?

**Evidence:** Experiments 1, 3, 5a, 5b, 5c, 7, 9

### Finite-regime findings

For a fixed unit vector over Haar-rotation randomness, a rotated coordinate has
the finite-sphere marginal with variance `1/d`, which approaches a Gaussian as
dimension grows. The experiments provide the following finite-regime evidence:

- Empirical standard deviation matches `1/sqrt(d)` over dimensions 128--3072.
  Unit normalization fixes this pooled second moment, so the match checks scale
  rather than independently testing Gaussian shape (Phases 3, 5a).
- Skewness remains near zero across all dimensions (Phase 3, 5a).
- Excess kurtosis moves overall toward zero, with non-monotonic intermediate
  values (Phases 3, 5a).

The practical sparse-source ablation shows that rotation can make this fixed
scalar-quantization pipeline substantially more effective:

- For sparse vectors (sqrt(d) active coordinates), rotation reduces MSE by
  factors ranging from 2.8x at (d=128, 2b) to 3624x at (d=1536, 8b)
  (Phase 5b).
- These factors include correction of the severe clipping/range mismatch
  between the unrotated sparse coordinates and the fixed `+-4/sqrt(d)` range.
- Rotated sparse reconstruction and code-usage summaries are close to the
  separately measured Gaussian baselines, but distributional equivalence is
  not tested (Phases 5b, 5c).
- Gaussian and spherical codebooks have close mean performance after rotation
  on SIFT, Gaussian, and sparse sources, with nonzero condition-level
  differences (Phases 7, 9).

Rotation is neutral within about 1% for the tested isotropic Gaussian source
(Phase 9). For an isotropic Gaussian direction,
rotation changes neither the coordinate distribution nor the reconstruction
quality. This is expected from rotational invariance.

### What the experiments do not establish

- Whether rotation benefits other structured distributions not tested
  (block-sparse, low-rank, clustered, heavy-tailed).
- Whether the rotation benefit persists for very low dimensions (<64) where
  concentration of measure is weaker.
- Whether alternative orthogonal transforms (DCT, Hadamard, learned) would
  perform differently.
- Rotation-seed sensitivity in the mostly single-seed Phases 2--7. Phase 1
  changes both the input draw and rotation, so it does not isolate this effect.

### Confidence

**Strong within the specified ablation:** Rotation greatly reduces distortion
for the tested `sqrt(d)`-sparse source and fixed-range quantizer.

**Moderate:** Gaussian/sphere marginal agreement for the tested sources. The
exact marginal distribution after rotation for real
embeddings (beyond SIFT) is not characterized. The degree to which real
embeddings are already "Gaussian enough" without rotation is not measured.

![Phase 5 rotation ablation rate-distortion comparison](../assets/figures/phase-05-rotation-rate-distortion.png)

---

## B. Quantization

**Question:** Does the choice of scalar quantizer dominate the error?

**Evidence:** Experiments 2, 4, 7, 9

### What the experiments establish

The choice between uniform and non-uniform quantization is the dominant
performance factor at low bitrates:

- Gaussian Lloyd-Max reduces MSE over fixed-range uniform by 2.4x at
  4 bits, 3.0x at 2 bits, and 5.4x at 2 bits for some configurations
  (Phases 4, 7).
- The benefit decays smoothly with bitrate and disappears by 8 bits for
  all tested sources (Phases 4, 7, 9).
- On real SIFT at 128 dimensions, the factors are larger: 29x at 1 bit,
  5.3x at 2 bits, 3.0x at 3 bits, 2.3x at 4 bits (Phase 9).

The specific form of non-uniform quantizer matters far less:

- Gaussian Lloyd-Max and spherical-density TurboQuant mean MSE differ by at
  most 0.22% across 72 Phase 7 conditions.
- Across 66 Phase 9 matched conditions, their signed mean relative normalized-
  MSE difference is -0.054%, mean absolute difference is 0.074%, and individual
  differences range from -0.65% to +0.47%.
- Sample-fitted and Gaussian-density Lloyd-Max differ by at most 0.93% in
  Phase 4. Both are fitted numerically through a weighted grid.

Range optimization captures much of the non-uniform benefit:

- Optimized uniform quantization reduces MSE by 2.96x at 2 bits vs 3.00x
  for Gaussian Lloyd-Max (Phase 4).

### What the experiments do not establish

- Whether the measured Gaussian Lloyd-Max/spherical-density closeness holds at
  very low dimensions (<64) where the Gaussian approximation to the sphere
  marginal is less accurate.
- Whether alternative non-uniform designs (companding, entropy-coded
  quantization) would provide additional benefit.
- The fixed +-4/sqrt(d) uniform baseline may not represent the best
  possible uniform quantizer for all conditions.

### Confidence

**Strong within tested metrics:** Non-uniform quantization outperforms the
specified fixed-range uniform baseline at low bitrates. Differences among the
tested non-uniform designs are much smaller in mean MSE.

**Moderate:** The exact crossover point where quantizer design becomes
irrelevant depends on source distribution and dimension; the observed
convergence at 8 bits may not hold for all distributions.

![Phase 4 quantizer rate-distortion tradeoff](../assets/figures/phase-04-rate-distortion.png)

---

## C. Dimension

**Question:** How does dimension affect quantization behavior?

**Evidence:** Experiments 3, 5a, 5b, 7

### What the experiments establish

Reconstruction quality is dimension-invariant for normalized Gaussian
sources at 4 bits:

- Cosine similarity remains at approximately 0.9884 from d=128 to d=3072
  (Phase 3).
- This holds for both uniform and non-uniform quantizers (Phase 7).

Higher dimensions improve auxiliary properties:

- Codebook utilization increases with dimension (65% at d=128 to 89% at
  d=3072 for uniform 4-bit) (Phase 3).
- Excess kurtosis changes overall from about -0.046 to -0.003, without a
  monotonic empirical sequence (Phase 3).
- The rotation benefit for sparse sources increases with dimension (Phase 5b).
  In the source generator, the active count is `sqrt(d)`, so the active
  fraction `1/sqrt(d)` decreases with dimension.

Per-coordinate MSE decreases with `1/d` for normalized vectors at fixed bits
per coordinate (Phase 3). Coordinate signal scale and absolute error both
shrink with normalization while relative vector error remains approximately
constant; this is not evidence that larger dimensions improve relative quality.

### What the experiments do not establish

- Dimension-scaling behavior for non-Gaussian source distributions.
- Whether the dimension-invariant cosine property holds at very low
  dimensions (<64) or very high dimensions (>3072).
- The interaction between dimension and extremely low bitwidths (1 bit).

### Confidence

**Strong within the sweep:** Cosine similarity is approximately
dimension-invariant for the normalized-Gaussian source at 4 bits. Higher-order
marginal diagnostics move overall toward the Gaussian approximation.

**Moderate:** The dimension-invariant property may not generalize to all
source distributions.

---

## D. Calibration

**Question:** Does global norm calibration materially improve results?

**Evidence:** Experiments 7, 9

### What the experiments establish

Global norm calibration has negligible average effect:

- Calibration scale factors cluster within 0.3% of unity across all
  dimensions and bitwidths (Phase 7).
- Across individual Phase 7 conditions, Norm-Calibrated TurboQuant changes mean MSE by at
  most a 0.20% reduction or a 0.01% increase.
- Phase 9 reports that norm calibration changes normalized MSE by less than
  0.12% on average across all tested conditions.

Per-vector unit renormalization has a more nuanced effect:

- It eliminates norm error and preserves cosine similarity (Phase 9).
- It harms MSE at 1--2 bits because forcing unit norm after coarse
  quantization introduces systematic distortion (Phase 9).
- Its MSE effect is mixed at 3 bits and favorable across the tested conditions
  from 4 bits upward (Phase 9).

### What the experiments do not establish

- Whether calibration matters more for very low dimensions or for specific
  applications where norm preservation is critical.
- Whether per-coordinate calibration (rather than global scalar calibration)
  would provide measurable benefit.
- Whether calibration effects are different for other source distributions.

### Confidence

**Strong:** Global norm calibration has negligible average effect on MSE.

**Moderate:** The per-vector renormalization tradeoff (MSE vs cosine) is
understood but its practical implications for retrieval are not fully
characterized by these experiments alone.

---

## E. Physical Compression

**Question:** Does bit packing produce the expected storage reduction?

**Evidence:** Experiment 6

### What the experiments establish

Bit packing is an exact lossless serialization layer:

- 0 mismatched codes in roundtrip validation across all conditions.
- 2-bit packing: 4x compression vs uint8 at aligned dimensions.
- 4-bit packing: 2x compression vs uint8 at aligned dimensions.
- Padding overhead is bounded by the final partial byte and is zero at all
  standard embedding dimensions (128, 256, 512, 768, 1024, 1536).

The distinction between logical and physical compression is resolved:

- A 4-bit tensor stored as uint8 consumes 8 bits per coordinate, not 4.
- Packing is required to realize the nominal compression ratio.

### What the experiments do not establish

- Production latency with optimized kernels (current measurements are
  Python/NumPy reference implementation).
- End-to-end storage cost including metadata, indices, and container
  overhead.
- Integration with disk I/O and memory-mapped access patterns.

### Confidence

**Strong:** Packing achieves theoretical compression ratios with exact
roundtrip correctness.

![Phase 6 compression ratio versus dimension](../assets/figures/phase-06-compression-ratio.png)

---

## F. Retrieval

**Question:** How does the current data-oblivious implementation compare
with PQ/OPQ?

**Evidence:** Experiment 8

### What the experiments establish

The validated hardened Phase 8 run uses 1,000,000 normalized SIFT vectors,
200 queries, seeds 40--42, and the M-scaled PQ/OPQ training requirement. It
reports the following cosine/IP pattern:

- PQ has the highest mean Recall@10 at 128 and 256 bits/vector: 0.2262 and
  0.4077, respectively. TurboQuant is 0.1997 and 0.1625 at those rates.
- At 512 bits/vector, OPQ has the highest mean Recall@10 (0.6980), with PQ at
  0.6863 and TurboQuant at 0.4858. OPQ's confidence interval partially
  separates from PQ's, so that narrow lead should not be overstated.
- TurboQuant quantizer setup is sub-second compared with seconds to minutes of
  PQ/OPQ training; TurboQuant index construction still scans and encodes the
  database (Phase 8).
- Reported resident index footprints are effectively identical across methods
  at matched rates; this is not whole-process RSS (Phase 8).
- TurboQuant's reference search was slower than optimized FAISS kernels; that
  timing remains implementation-dependent (Phase 8).

### Important caveats

- These are normalized-SIFT cosine/IP results, not canonical SIFT1M L2.
  Direct comparison with published SIFT1M L2 figures is invalid.
- The hardened protocol requires `M * 2**bits * 39` training vectors. It is
  designed to remove the archived runs' training-adequacy limitation.
- TurboQuant search latency reflects a PyTorch reference implementation,
  not an inherent algorithmic limit.

### What the experiments do not establish

- Whether an optimized TurboQuant search kernel would close the latency gap.
- Whether TurboQuant would perform differently on other datasets or under
  L2 distance.
- Comparison with RaBitQ or other data-oblivious retrieval methods.

### Confidence

**Moderate within this protocol:** The hardened run has three algorithm seeds
and 200 normalized-SIFT cosine/IP queries. It supports the stated rate-matched
comparison, not a general ANN, L2-SIFT, or paper-pipeline conclusion.

![Phase 8 recall versus resident footprint at 1M scale](../assets/figures/phase-08-1m-quality-storage-tradeoff.png)

---

## G. Overall TurboQuant Interpretation

**Question:** What does the complete evidence suggest about the role of
rotation, scalar quantization, data independence, physical packing, and
compact retrieval in this implementation?

### What the experiments collectively establish

1. **Rotation has a large condition-specific effect.** For the tested sparse
   source and fixed-range quantizer, it redistributes energy and greatly
   reduces clipping mismatch. The evidence does not establish necessity for
   arbitrary structured sources or source-adapted unrotated quantizers.

2. **Non-uniform quantization provides the dominant distortion reduction.**
   Source-matched quantizers (Lloyd-Max, spherical-density) reduce MSE by
   2--5x at low bitrates relative to uniform. The benefit decays with rate
   and vanishes by 8 bits.

3. **TurboQuant-specific variants show little mean-MSE separation here.**
   Gaussian Lloyd-Max and spherical-density quantizers are numerically close,
   and global norm calibration has negligible average effect in the tested
   regimes. This is component-level empirical evidence, not validation of the
   full paper or a universal equivalence result.

4. **Physical compression is a solved layer.** Bit packing achieves
   theoretical compression ratios with exact correctness and negligible
   overhead at standard dimensions.

5. **The hardened retrieval comparison favors trained PQ/OPQ.** In this
   normalized-SIFT cosine/IP protocol, PQ leads at 128/256 bits and OPQ at 512
   bits. TurboQuant's data-oblivious setup avoids training; database encoding
   is still required. Its reference-scan latency is implementation-dependent.

### The decomposition

The TurboQuant pipeline can be decomposed into components with empirically
characterized contributions:

| Component | Effect | Evidence strength |
|-----------|--------|-------------------|
| Random rotation | 2.8x--3624x MSE reduction for tested sparse/fixed-range conditions | Strong within tested source |
| Tested non-uniform quantizers | 2--5x MSE reduction at low rates vs specified uniform baseline | Strong within tested baselines |
| Spherical-density vs Gaussian quantizer | Mean differences small; individual Phase 9 differences up to 0.65% | Strong numerical evidence |
| Norm calibration | At most 0.20% mean-MSE reduction in Phase 7; <0.12% average change in Phase 9 | Strong within tested metrics |
| Bit packing | Exact theoretical compression | Strong |
| Compact retrieval | Trails PQ/OPQ at matched rates on this benchmark | Strong |

### What the project is and is not

This project **is**:

- A from-scratch implementation of selected TurboQuant-inspired quantization
  components
- An empirical study of the rotation + scalar quantization mechanism
- A component-level reproduction isolating the contribution of each design
  choice
- An honest characterization of both positive findings (rotation works,
  quantizer choice matters) and negative findings (TurboQuant-specific
  spherical-density advantage is not observed in mean MSE, and PQ/OPQ
  outperform on this benchmark)

This project **is not**:

- Novel algorithmic research
- A full reproduction of the TurboQuant paper (RaBitQ, canonical SIFT1M L2,
  production kernels, named paper figures are not reproduced)
- A claim of TurboQuant superiority
- A production vector database

---

## Remaining Scientific Questions

The following could not be established from the available evidence:

- How TurboQuant would perform on canonical SIFT1M L2 (the standard
  benchmark against which the paper reports results).
- How TurboQuant compares to RaBitQ, the other major data-oblivious method.
- Whether an optimized native-kernel TurboQuant search would change the
  retrieval ranking relative to PQ/OPQ.
- How the results generalize beyond normalized-SIFT to other embedding
  types (text embeddings, multimodal embeddings, model-specific
  representations).
- Whether the measured Gaussian Lloyd-Max/spherical-density closeness holds at
  very low dimensions (<64) where the concentration-of-measure
  approximation is weaker.
- Whether alternative rotation strategies (learned rotations, structured
  random matrices) would perform differently.
