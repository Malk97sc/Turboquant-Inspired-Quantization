# Experiment Evidence Matrix

Quantitative summary of every experiment, derived from actual artifacts.

---

## Experiment 01 -- Rotation Analysis

| Field | Value |
|-------|-------|
| Scientific question | How much reconstruction variability comes from rotation randomness alone versus input randomness alone at 512d/4b? |
| Input distribution | Normalized Gaussian vectors, N(0, I) on unit sphere |
| Dimensions | 512 |
| Bitrates | 4 bits (16 levels) |
| Methods | Uniform scalar quantizer, nearest-level assignment |
| Seeds | 200 rotation seeds (0--199) with fixed input seed 42; 200 input seeds (0--199) with fixed rotation seed 42 |
| Main metrics | Cosine similarity, MSE, unique codes |
| Result artifact | `phase_01_rotation_analysis/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Fixed-input/vary-rotation: cosine 0.988384 +/- 0.000514, MSE 4.54e-05 +/- 2.01e-06; fixed-rotation/vary-input: cosine 0.988366 +/- 0.000493, MSE 4.54e-05 +/- 1.93e-06 |
| Main interpretation | Rotation-only and input-only variability are both small and numerically similar at this operating point |
| Main limitation | Single operating point; one fixed vector in the rotation study and one fixed rotation in the input study |
| Evidence strength | Moderate for local variability decomposition; insufficient for broader source or rate generalization |
| Reproducibility | `uv run experiments/01_rotation_analysis.py --dims 512 --bits 4 --n 200` |

## Experiment 02 -- Bitwidth Study

| Field | Value |
|-------|-------|
| Scientific question | How does reconstruction quality change with bitrate? |
| Input distribution | Normalized Gaussian vectors (seed 42) |
| Dimensions | 1536 |
| Bitrates | 2, 3, 4, 5, 6, 8 bits |
| Methods | Uniform scalar quantizer, nearest-level |
| Seeds | 1 (seed 42) |
| Main metrics | Cosine similarity, MSE, relative L2, code utilization, compression ratio |
| Result artifact | `phase_02_bitwidth_study_nearest/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Cosine: 0.819 (2b) to 0.99996 (8b); MSE decreases approximately 4x per added bit over 2--8 bits |
| Main interpretation | Smooth, monotonic rate-distortion tradeoff; operating-point choice requires an external target |
| Main limitation | Single dimension and source distribution; fixed clipping range may not be optimal at all rates |
| Evidence strength | Strong |
| Reproducibility | `uv run experiments/02_bitwidth_study.py` |

## Experiment 03 -- Dimension Scaling

| Field | Value |
|-------|-------|
| Scientific question | How does dimensionality affect quantization and Gaussianity? |
| Input distribution | Normalized Gaussian vectors (seed 42) |
| Dimensions | 128, 256, 512, 768, 1024, 1536, 3072 |
| Bitrates | 4 bits |
| Methods | Uniform scalar quantizer, nearest-level |
| Seeds | 1 (seed 42) |
| Main metrics | Cosine, MSE, empirical/theoretical std, skewness, kurtosis, code utilization |
| Result artifact | `phase_03_dimension_scaling_nearest/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Cosine ~0.9884 across all dims; empirical std matches 1/sqrt(d) within 0.4% |
| Main interpretation | Cosine and relative vector error are approximately dimension-invariant; per-coordinate MSE falls as 1/d from normalization |
| Main limitation | Single source distribution, seed, and bitwidth; std scaling is imposed by unit norm and is not a Gaussianity test |
| Evidence strength | Strong (for Gaussian sources) |
| Reproducibility | `uv run experiments/03_dimension_scaling.py` |

## Experiment 04 -- Quantizer Comparison

| Field | Value |
|-------|-------|
| Scientific question | How do uniform and Lloyd-Max quantizers compare? |
| Input distribution | Normalized Gaussian vectors (eval seed 42, calib seed 7) |
| Dimensions | 1536 |
| Bitrates | 2, 3, 4, 5, 6, 8 bits |
| Methods | Fixed uniform, optimized uniform, Gaussian Lloyd-Max, learned Lloyd-Max |
| Seeds | 1 (rotation seed 42) |
| Main metrics | Cosine, MSE, relative L2, code utilization |
| Result artifact | `phase_04_quantizer_comparison_nearest/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Lloyd-Max/uniform MSE: 3.00x(2b) → 1.00x(8b); learned/Gaussian within 0.93% |
| Main interpretation | Non-uniform quantization provides dominant low-rate benefit; optimized range captures most of the gain |
| Main limitation | Single source distribution; single dimension; fixed clipping range for uniform baseline |
| Evidence strength | Strong |
| Reproducibility | `uv run experiments/04_quantizer_comparison.py` |

## Experiment 05a -- Gaussianity Analysis

| Field | Value |
|-------|-------|
| Scientific question | Do rotated coordinates follow N(0, 1/d)? |
| Input distribution | Normalized Gaussian vectors (seed 42) |
| Dimensions | 128, 256, 512, 768, 1024, 1536, 3072 |
| Bitrates | N/A (no quantization) |
| Methods | Random orthogonal rotation only |
| Seeds | 1 (seed 42) |
| Main metrics | Mean, std, skewness, excess kurtosis, KS statistic, normality test |
| Result artifact | `phase_05_gaussianity_analysis/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Std matches 1/sqrt(d); skewness ~0; excess kurtosis: -0.044(d=128) -> -0.003(d=3072) |
| Main interpretation | Sphere-marginal shape is close to its Gaussian approximation; normalized-Gaussian input is rotationally invariant |
| Main limitation | Does not measure a causal rotation effect; pooled coordinates are dependent; omnibus normality rejects at 4 of 7 dimensions |
| Evidence strength | Moderate for approximation shape; exact 1/d second moment is structural |
| Reproducibility | `uv run experiments/05_gaussianity_analysis.py` |

## Experiment 05b -- Rotation Ablation

| Field | Value |
|-------|-------|
| Scientific question | Does rotation improve reconstruction for sparse inputs? |
| Input distribution | Sparse vectors: sqrt(d) active coordinates, normalized |
| Dimensions | 128, 256, 512, 768, 1024, 1536 |
| Bitrates | 2, 3, 4, 5, 6, 8 bits |
| Methods | No rotation vs random rotation, uniform quantizer |
| Seeds | 1 (rotation seed 42) |
| Main metrics | Cosine, MSE, relative L2, code utilization |
| Result artifact | `phase_05_rotation_ablation_nearest/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | MSE reduction from rotation: 2.8x(d=128,2b) to 3624x(d=1536,8b) |
| Main interpretation | Rotation greatly reduces error for this sparse source and fixed quantizer; benefit grows with dimension and bitwidth |
| Main limitation | Single sparsity model, fixed range with severe unrotated clipping mismatch, synthetic source, single rotation seed |
| Evidence strength | Strong for the specified pipeline; not a universal necessity result |
| Reproducibility | `uv run experiments/06_rotation_ablation.py` |

## Experiment 05c -- Codebook Utilization

| Field | Value |
|-------|-------|
| Scientific question | How does rotation affect codebook usage? |
| Input distribution | Gaussian and sparse vectors |
| Dimensions | 1536 |
| Bitrates | 2, 3, 4, 5, 6, 8 bits |
| Methods | No rotation vs random rotation |
| Seeds | 1 |
| Main metrics | Entropy, effective codes, occupancy, utilization, quantization efficiency |
| Result artifact | `phase_05_codebook_utilization_nearest/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Rotation increases sparse entropy 12.2x at 4b; unique-code occupancy overstates usage |
| Main interpretation | Entropy and effective-code count reveal concentration hidden by unique-code occupancy; no causal entropy-distortion link is tested |
| Main limitation | Single dimension; synthetic sources; single seed |
| Evidence strength | Strong |
| Reproducibility | `uv run experiments/07_codebook_utilization.py` |

## Experiment 06 -- Bit Packing

| Field | Value |
|-------|-------|
| Scientific question | What is the actual storage reduction from bit packing? |
| Input distribution | Arbitrary (packing is codec-agnostic) |
| Dimensions | 127, 128, 129, 255, 256, 257, 511, 512, 513, 1023, 1024, 1025, 1535, 1536, 1537 |
| Bitrates | 2, 4, 8 bits |
| Methods | Pack/unpack roundtrip |
| Seeds | N/A |
| Main metrics | Packed bytes, compression ratio, padding overhead, pack/unpack latency |
| Result artifact | `phase_06_bit_packing/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | 4x(vs uint8) at 2b, 2x at 4b, 1x at 8b; 0 roundtrip errors |
| Main interpretation | Packing is lossless; achieves theoretical compression; padding negligible at standard dims |
| Main limitation | Python/NumPy reference latency; container overhead excluded |
| Evidence strength | Strong |
| Reproducibility | `uv run experiments/08_bit_packing.py` |

## Experiment 07 -- TurboQuant Components

| Field | Value |
|-------|-------|
| Scientific question | How do TurboQuant components compare to Gaussian Lloyd-Max baseline? |
| Input distribution | Gaussian and sparse vectors (seed 42) |
| Dimensions | 128, 256, 512, 768, 1024, 1536 |
| Bitrates | 2, 3, 4, 5, 6, 8 bits |
| Methods | Uniform, Gaussian Lloyd-Max, TurboQuant (spherical-density), Norm-Calibrated TurboQuant |
| Seeds | 1 (rotation seed 42) |
| Main metrics | MSE, cosine, reconstruction norm, norm scale |
| Result artifact | `phase_07_turboquant_component_study/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Lloyd-Max/TQ mean MSE within 0.22%; norm-calibrated/TQ mean-MSE ratio 0.9980--1.0001; norm scale within 0.3% of unity |
| Main interpretation | Spherical-density and calibration provide no material mean-MSE advantage over Gaussian Lloyd-Max in this regime |
| Main limitation | Synthetic vectors; single rotation seed; aggregate metrics |
| Evidence strength | Strong |
| Reproducibility | `uv run experiments/09_turboquant_reproduction.py` |

## Experiment 08 -- Retrieval Evaluation

| Field | Value |
|-------|-------|
| Scientific question | How does TurboQuant retrieval compare to rate-matched PQ/OPQ? |
| Input distribution | Normalized SIFT (cosine/IP), 128 dimensions |
| Dimensions | 128 |
| Bitrates | 128, 256, 512 bits/vector (TQ: 1/2/4 bits/dim) |
| Methods | PQ, OPQ (FAISS), TurboQuant (packed compact code) |
| Seeds | 3 algorithm seeds (40, 41, 42) |
| Main metrics | Recall@1/10/100, search latency, quantizer setup/training time, resident index footprint |
| Result artifact | `phase_08_faiss_rate_matched/phase08_sift_1m_hardened_batch256_8threads_20260813/` |
| Conclusion file | `phase08_sift_1m_hardened_batch256_8threads_20260813/conclusion.md` |
| Main quantitative finding | PQ Recall@10 leads at 128/256 bits (0.2262/0.4077); OPQ leads at 512 bits (0.6980); TurboQuant is 0.1997/0.1625/0.4858 |
| Main interpretation | The hardened protocol evaluates the data-oblivious stage-1 codec against adequately trained PQ/OPQ; PQ/OPQ lead this normalized-SIFT cosine/IP comparison |
| Main limitation | Normalized-SIFT cosine/IP only; PyTorch reference search; stage-1-only codec without the paper's QJL residual/unbiased-IP stage |
| Evidence strength | Moderate within this normalized-SIFT cosine/IP protocol |
| Reproducibility | See the Phase 8 protocol for the exact command |

## Experiment 09 -- Component Reproduction

| Field | Value |
|-------|-------|
| Scientific question | Which TurboQuant components matter most? |
| Input distribution | Gaussian, sparse, real SIFT |
| Dimensions | 64, 128, 256, 512, 768 |
| Bitrates | 1, 2, 3, 4, 6, 8 bits |
| Methods | 6 pipelines: uniform, Gaussian Lloyd-Max, spherical ±rotation, ±calibration, renorm |
| Seeds | 5 (40--44) |
| Main metrics | Normalized MSE, cosine, norm error, code entropy |
| Result artifact | `phase_09_component_reproduction/` |
| Conclusion file | `conclusion.md` |
| Main quantitative finding | Lloyd-Max/Unif on SIFT: 29x(1b), 5.3x(2b), 3.0x(3b), 2.3x(4b); spherical/Gaussian mean absolute relative difference 0.074%, individual range -0.65% to +0.47% |
| Main interpretation | Low-rate quantizer and sparse-source rotation effects dominate; spherical/Gaussian differences are small but nonzero; calibration is small on average |
| Main limitation | Component reproduction only; no RaBitQ, no canonical SIFT1M L2, no production kernels |
| Evidence strength | Strong |
| Reproducibility | `uv run experiments/11_paper_reproduction.py` (see conclusion for exact command) |

---

## Cross-Experiment Summary

| Finding | Supporting Experiments | Confidence |
|---------|----------------------|------------|
| Rotated tested-source marginals are close to the sphere/Gaussian model | 3, 5a, 9 | Moderate; finite-source scope |
| Rotation greatly reduces error for tested sparse/fixed-range conditions | 5b, 5c, 9 | Strong within tested pipeline |
| Tested non-uniform quantizers outperform specified uniform baselines at low bitrates | 2, 4, 7, 9 | Strong within baselines |
| Spherical-density is numerically close to Gaussian Lloyd-Max | 4, 7, 9 | Strong numerical evidence; not equivalence |
| Optimized range captures most of Lloyd-Max benefit | 4 | Strong |
| Norm calibration has negligible effect | 7, 9 | Strong |
| Reconstruction quality is dimension-invariant | 3, 7 | Strong |
| Bit packing achieves theoretical compression | 6 | Strong |
| PQ/OPQ > TurboQuant recall at matched rates on normalized-SIFT | 8 | Strong |
| TQ quantizer setup is negligible vs PQ/OPQ data-dependent training | 8 | Strong; database encoding remains required |
