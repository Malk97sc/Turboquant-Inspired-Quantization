# Theory Overview

TurboQuant's effectiveness rests on a few key mathematical observations about
high-dimensional geometry and scalar quantization. This section explains the
theoretical foundations.

## Core Idea

After normalization and random orthogonal rotation, high-dimensional vectors exhibit
highly predictable coordinate distributions. This property enables efficient scalar
quantization without requiring learned codebooks or per-dataset training.

The pipeline is:

1. **Normalize** the input vector to unit length.
2. **Rotate** using a Haar-distributed random orthogonal matrix.
3. **Quantize** each coordinate independently with a scalar quantizer.
4. **Pack** the resulting integer codes into a compact bit representation.

The rotation redistributes information across coordinates while preserving the total
vector energy. Because the rotation is data-oblivious (random, not learned), the
training cost is effectively zero.

![TurboQuant conceptual pipeline](../assets/diagrams/turboquant-pipeline.svg)

The repository's experiments then test which parts of this pipeline matter most:
rotation for source mismatch, quantizer design for low-rate distortion, packing
for physical storage, and retrieval against trained PQ or OPQ baselines.

## Key Concepts

| Concept | Page |
|---------|------|
| Random Orthogonal Rotation | [Random Rotation](random-rotation.md) |
| Scalar Quantization | [Scalar Quantization](scalar-quantization.md) |
| Gaussian Coordinate Distributions | [Gaussianity](gaussianity.md) |
| Rate-Distortion Trade-off | [Rate-Distortion](rate-distortion.md) |
| Compact Retrieval | [Compact Retrieval](compact-retrieval.md) |

## Empirical Anchor

![Phase 3 dimension versus Gaussianity scale](../assets/figures/phase-03-dimension-gaussianity.png)

The dimension-scaled variance law used throughout the theory section is not
just assumed in the implementation. In Phase 3, the empirical rotated-coordinate
standard deviation closely tracks the theoretical `1/sqrt(d)` curve across
dimensions 128 to 3072.

## References

Useful starting points for the theory behind this repository:

- TurboQuant itself:
  [TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate](https://arxiv.org/abs/2504.19874)
- Random projections and geometry preservation:
  [Total Variation Approximation of Random Orthogonal Matrices by Gaussian Matrices](https://arxiv.org/pdf/1704.06641),
  [Johnson-Lindenstrauss Lemma, Linear and Nonlinear Random Projections, Random Fourier Features, and Random Kitchen Sinks: Tutorial and Survey](https://arxiv.org/abs/2108.04172)
- Quantization foundations:
  [Quantization for Minimum Distortion](https://ieeexplore.ieee.org/iel5/18/22725/01056471.pdf),
  [Least Squares Quantization in PCM](https://ieeexplore.ieee.org/iel1/18/12145/00556623.pdf),
  [Quantization (Gray and Neuhoff tutorial overview)](https://infolab.stanford.edu/~jiali/pub/it_trans.pdf)
- ANN retrieval baselines:
  [Product Quantization for Nearest Neighbor Search](https://hal.inria.fr/inria-00514462/),
  [Optimized Product Quantization for Approximate Nearest Neighbor Search](https://www.cv-foundation.org/openaccess/content_cvpr_2013/html/Ge_Optimized_Product_Quantization_2013_CVPR_paper.html),
  [Billion-Scale Similarity Search with GPUs](https://arxiv.org/abs/1702.08734)
