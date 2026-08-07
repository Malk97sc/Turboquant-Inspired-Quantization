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

## Key Concepts

| Concept | Page |
|---------|------|
| Random Orthogonal Rotation | [Random Rotation](random-rotation.md) |
| Scalar Quantization | [Scalar Quantization](scalar-quantization.md) |
| Gaussian Coordinate Distributions | [Gaussianity](gaussianity.md) |
| Rate-Distortion Trade-off | [Rate-Distortion](rate-distortion.md) |
| Compact Retrieval | [Compact Retrieval](compact-retrieval.md) |

## References

For a complete mathematical treatment, see the original theory document
in the repository.
