# Orthogonal Transformations

## Introduction

Orthogonal transformations are one of the fundamental tools used throughout TurboQuant.

They allow vectors to be rotated in high-dimensional spaces without altering their intrinsic geometric properties.

In particular, orthogonal transformations preserve:

- Euclidean norms
- Inner products
- Distances
- Angles
- Cosine similarity

Because of these properties, random orthogonal rotations can redistribute information across coordinates while preserving the original geometry of the embedding space.

The purpose of this document is to summarize the theoretical foundations of orthogonal transformations and explain their role in high-dimensional vector processing.

## Notation

Let

$$
x \in \mathbb{R}^{d}
$$

be a vector in a (d)-dimensional Euclidean space.

Let

$$
R \in O(d)
$$

be an orthogonal matrix satisfying

$$
R^T R = I.
$$

The transformed vector is

$$
y = Rx.
$$

## Proposition 1: Definition of an Orthogonal Transformation

A linear transformation

$$
T : \mathbb{R}^{d}
\rightarrow
\mathbb{R}^{d}
$$

is orthogonal if its matrix representation satisfies

$$
R^TR = I.
$$

Equivalently,

$$
R^{-1}=R^T.
$$

Therefore, the inverse transformation is simply the transpose of the matrix.

### Implication

Orthogonal transformations are numerically stable and computationally efficient because matrix inversion reduces to transposition.

## Proposition 2: Norm Preservation

Orthogonal transformations preserve Euclidean norms.

For any vector

$$
x \in \mathbb{R}^{d},
$$

we have

$$
\|Rx\|_2^2 = (Rx)^T(Rx) = x^TR^TRx = x^TIx = \|x\|_2^2
$$

Therefore,

$$
|Rx|_2
=
|x|_2.
$$

### Implication

The total energy of the vector remains unchanged after transformation.

No information is amplified or attenuated.

## Proposition 3: Inner Product Preservation

Let

$$
x,y \in \mathbb{R}^{d}.
$$

The inner product between transformed vectors satisfies

$$
(Rx)^T(Ry)
= x^TR^TRy = x^TIy = x^Ty.
$$

Therefore,

$$
\langle Rx,Ry\rangle
=
\langle x,y\rangle.
$$

### Implication

Orthogonal transformations preserve all pairwise geometric relationships between vectors.

## Proposition 4: Distance Preservation

Let

$$
x,y \in \mathbb{R}^{d}.
$$

The Euclidean distance between transformed vectors is

$$
|Rx-Ry|_2.
$$

Using linearity,

$$
|Rx-Ry|_2
=

|R(x-y)|_2.
$$

Applying norm preservation,

$$
|R(x-y)|_2
=

|x-y|_2.
$$

Thus,

$$
|Rx-Ry|_2
=
|x-y|_2.
$$

### Implication

Nearest-neighbor relationships remain exactly unchanged after transformation.

This property is essential for similarity search systems.

## Proposition 5: Angle Preservation

The angle between two vectors is defined by

$$
\cos\theta
=
\frac{x^Ty}
{|x|_2|y|_2}.
$$

Using inner-product preservation and norm preservation,

$$
\cos(Rx,Ry)
=
\frac{(Rx)^T(Ry)}
{|Rx|_2|Ry|_2}
=
\frac{x^Ty}
{|x|_2|y|_2}.
$$

Therefore,

$$
\cos(Rx,Ry)
=
\cos(x,y).
$$

### Implication

Cosine similarity is invariant under orthogonal transformations.

Embedding systems based on cosine distance therefore preserve their geometry exactly.

## Proposition 6: Determinant and Geometric Interpretation

For any orthogonal matrix,

$$
\det(R)
=
\pm 1.
$$

If

$$
\det(R)=1,
$$

the transformation represents a rotation.

If

$$
\det(R)=-1,
$$

the transformation represents a reflection combined with a rotation.

### Implication

Orthogonal transformations correspond to rigid motions of Euclidean space.

They change coordinates without changing geometry.

## Proposition 7: Random Orthogonal Rotations

The notation $\mathrm{Haar}(O(d))$ refers to the Haar probability measure defined on the orthogonal group $O(d)$. It represents a uniformly random rotation and/or reflection in $d$-dimensional space.

Let

$$
R
\sim
\mathrm{Haar}(O(d))
$$

be sampled uniformly from the orthogonal group. 

In code, Gaussian QR decomposition is followed by diagonal sign correction. The correction is
required because the raw QR factorization uses a sign convention; the corrected matrix follows the
Haar distribution on $O(d)$.

For a fixed unit vector

$$
u \in S^{d-1},
$$

define

$$
z = Ru.
$$

Because the Haar measure is rotationally invariant,

$$
z
\sim
\mathrm{Uniform}(S^{d-1}).
$$

Therefore, random orthogonal rotations map any fixed unit vector to a uniformly distributed point on the hypersphere.

### Implication

The information originally concentrated in specific coordinates becomes evenly distributed across all dimensions.

This property is fundamental for efficient quantization.

## Proposition 8: Coordinate Distribution in High Dimensions

Let

$$
z = Ru
$$

where

$$
u \in S^{d-1}
$$

and

$$
R
\sim
\mathrm{Haar}(O(d)).
$$

As

$$
d \rightarrow \infty,
$$

each coordinate satisfies

$$
z_i
\overset{d}{\longrightarrow}
\mathcal N
\left(
0,
\frac{1}{d}
\right).
$$

The theoretical variance is

$$
\operatorname{Var}(z_i)
=
\frac{1}{d}.
$$

Therefore,

$$
\sigma
=
\frac{1}{\sqrt d}.
$$

### Implication

High-dimensional random rotations produce highly predictable coordinate distributions.

This phenomenon is one of the key theoretical foundations behind TurboQuant.

## Proposition 9: Reversibility

Given

$$
y = Rx,
$$

the original vector can be recovered exactly using

$$
x
=

R^T y.
$$

This follows directly from

$$
R^{-1}=R^T.
$$

Substituting,

$$
R^Ty
=
R^TRx
=
Ix
=
x.
$$

### Implication

Orthogonal transformations are lossless.

Any information loss in a compression pipeline originates from subsequent quantization rather than from the rotation itself.

## References

### Linear Algebra

1. *Introduction to Linear Algebra.* Strang, G. (2016). Wellesley-Cambridge Press.

2. *Matrix Analysis.* Horn, R. A., & Johnson, C. R. (2012). Cambridge University Press.

### High-Dimensional Geometry

1. *High-Dimensional Probability: An Introduction with Applications in Data Science.* Vershynin, R. (2018). Cambridge University Press.

2. *The Concentration of Measure Phenomenon.* Ledoux, M. (2001). American Mathematical Society.

### Random Matrix Theory

1. *How to Generate Random Matrices from the Classical Compact Groups.* Mezzadri, F. (2007). Notices of the American Mathematical Society.

2. *The Subgroup Algorithm for Generating Uniform Random Variables.* Diaconis, P., & Shahshahani, M. (1987). Probability in the Engineering and Informational Sciences.
