# Scope

## What This Project Is

This project is a **from-scratch implementation and empirical study** of
rotation-assisted scalar vector quantization. It implements known algorithms and
evaluates them systematically under controlled conditions.

The project demonstrates:

- Controlled experiments, with multi-seed uncertainty quantification in the
  retrieval and component-reproduction phases and explicit single-seed limits
  in most earlier phases.
- Understanding of concentration of measure and its implications for quantization.
- Honest reporting of negative results.
- Component-level reproduction of TurboQuant's core mechanisms.

## What This Project Is NOT

This project is **not**:

- **Novel research.** The TurboQuant algorithm comes from the paper by Google
  Research; this is an independent reimplementation.
- **A full paper reproduction.** RaBitQ, paper-specific production kernels, exact
  dataset configurations, and named figures/tables are not reproduced.
- **A production vector database.** The compact-code search is a correctness-oriented
  PyTorch reference, not a native-kernel production implementation.
- **A claim of TurboQuant superiority.** On the evaluated normalized-SIFT cosine/IP
  benchmark, data-dependent PQ/OPQ achieve higher recall at matched bit budgets.

## Evaluation Scope

The current benchmark uses normalized SIFT vectors evaluated under cosine/inner-product
retrieval. This is a legitimate evaluation regime, but it is **not** the canonical
SIFT1M L2 protocol. Results should not be compared directly against published SIFT1M L2
benchmarks.
