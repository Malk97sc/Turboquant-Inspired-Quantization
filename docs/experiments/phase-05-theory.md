# Phase 5 -- Theory Validation

**Question:** Do rotated coordinates follow the predicted $N(0, 1/d)$ distribution,
and does rotation improve reconstruction for non-Gaussian inputs?

**Pillar:** 1 -- Mathematical Foundations, 3 -- Component Ablations

## Components

This phase combines three sub-experiments:

### 5a -- Gaussianity Analysis

Tests whether rotated coordinates of normalized Gaussian vectors match the
$N(0, 1/d)$ distribution across dimensions 128--3072 (1000 vectors per dimension).

**Key findings:** Empirical standard deviation matches $1/\sqrt{d}$ to within
0.4% at every dimension. Skewness remains near zero. Excess kurtosis approaches
zero as dimension increases (from -0.046 at d=128 to -0.003 at d=3072).

Detailed report at `results/turboquant_minimal/phase_05_gaussianity_analysis/conclusion.md`

### 5b -- Rotation Ablation

Compares reconstruction quality with and without random rotation for sparse
vectors (sqrt(d) active coordinates) across dimensions 128--1536 and bitwidths
2--8.

**Key findings:** Rotation is decisive for sparse inputs. At d=1536, 8 bits,
rotation reduces MSE by a factor of 3624x. The benefit increases with both
dimension and bitwidth. After rotation, reconstruction quality matches the
Gaussian baseline across all conditions.

Detailed report at `results/turboquant_minimal/phase_05_rotation_ablation_nearest/conclusion.md`

### 5c -- Codebook Utilization

Measures code entropy, effective utilization, and occupancy with and without
rotation for Gaussian and sparse sources at 1536 dimensions.

**Key findings:** At 4 bits, rotation increases sparse-source entropy from
0.243 to 2.971 bits (12.2x increase). Unique-code occupancy overstates useful
codebook usage for unrotated sparse vectors: they touch many codes but
concentrate probability on few. After rotation, sparse and Gaussian code
distributions become indistinguishable.

Detailed report at `results/turboquant_minimal/phase_05_codebook_utilization_nearest/conclusion.md`

## Artifacts

- Gaussianity: `results/turboquant_minimal/phase_05_gaussianity_analysis/`
- Rotation ablation: `results/turboquant_minimal/phase_05_rotation_ablation_nearest/`
- Codebook: `results/turboquant_minimal/phase_05_codebook_utilization_nearest/`
