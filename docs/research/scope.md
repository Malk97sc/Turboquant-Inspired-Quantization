# Scope

## What this project implements

This is a from-scratch empirical study of rotation-assisted scalar
quantization. The implemented path includes Haar/random orthogonal rotation,
Beta-density scalar quantization, Gaussian Lloyd-Max quantization,
reconstruction, packed codes, direct asymmetric stage-1 retrieval, and
repository-specific experimental extensions.

**Norm-Calibrated TurboQuant** is a global scalar norm calibration experiment.
It is a repository-defined extension, not a paper-defined TurboQuant variant.

## Critical fidelity boundary

The TurboQuant paper's complete inner-product method includes a second-stage
1-bit Quantized Johnson-Lindenstrauss (QJL) residual mechanism used for an
unbiased inner-product estimator. This repository does **not** implement that
QJL residual stage, the unbiased estimator, or the full paper
inner-product/nearest-neighbor pipeline.

Accordingly, the retrieval experiments evaluate a **stage-1-only,
TurboQuant-inspired codec**. They do not reproduce the paper's complete method
and must not be used as evidence for general TurboQuant claims.

## What the study does not claim

- Novel research or ownership of the TurboQuant method.
- A paper-faithful full reproduction, including QJL residual estimation.
- A production vector database or native-kernel latency comparison.
- Canonical SIFT1M L2 results; Phase 8 uses normalized-SIFT cosine/IP.
- TurboQuant superiority over PQ, OPQ, or broader ANN systems.

The conclusions are limited to the implementation, data regime, metrics, and
controlled protocols recorded in the linked result artifacts.
