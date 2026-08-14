# Research Objective

Build a from-scratch, reproducible implementation of selected
TurboQuant-inspired stage-1 components and experimentally investigate the
assumptions, design choices, and operating conditions that determine their
quantization and retrieval performance.

## Motivation

High-dimensional vector embeddings are the backbone of modern search and retrieval
systems. Storing them in FP32 costs 4 bytes per coordinate. TurboQuant proposes a
data-oblivious pipeline that compresses vectors to as few as 1-4 bits per coordinate
without requiring per-dataset training:

```
vector -> normalize -> Haar orthogonal rotation -> scalar quantization -> packed codes
```

For a fixed normalized vector and a Haar-random orthogonal transformation, each
rotated coordinate has the finite-dimensional sphere marginal with variance
$1/d$ over rotation randomness; that marginal approaches a Gaussian as dimension
increases. A single fixed rotation and arbitrary source distribution need not
produce independent or exactly Gaussian coordinates.

This project started as an attempt to understand TurboQuant by implementing it from
first principles. It evolved into a controlled empirical study of its mathematical
assumptions, quantization behavior, compression characteristics, and retrieval
performance.

The paper's second-stage 1-bit QJL residual mechanism and unbiased
inner-product estimator are not implemented. The retrieval study therefore
evaluates a stage-1-only TurboQuant-inspired codec, not the complete paper
inner-product method.

## Research Pillars

The project is organized around five conceptual pillars:

1. **Mathematical Foundations** -- Why do random rotations enable effective scalar
   quantization in high dimensions?
2. **Quantization Study** -- How does scalar quantizer choice affect distortion?
3. **Component Ablations** -- Which TurboQuant design choices actually matter?
4. **Physical Compression** -- What is the actual storage cost after bit packing?
5. **Retrieval Evaluation** -- Does the quantized representation remain useful for
   vector search?
