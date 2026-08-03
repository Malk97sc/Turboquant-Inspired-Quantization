# Theory

## Introduction

TurboQuant is based on a simple but powerful observation: after normalization and random orthogonal rotation, high-dimensional vectors exhibit highly predictable coordinate distributions.

This property enables efficient scalar quantization without requiring learned codebooks or training procedures.

The purpose of this document is to summarize the theoretical foundations used throughout the project.

## Notation

Let $x \in \mathbb{R}^{d}$ be an embedding vector.

We define the normalized vector as:

$$
u = \frac{x}{\|x\|_2}
$$

such that:

$$
\|u\|_2 = 1
$$

Let

$$
R \in O(d)
$$

be a random orthogonal matrix sampled from the Haar distribution.

The implementation obtains this distribution by applying QR decomposition to a Gaussian matrix
and multiplying each column of $Q$ by the sign of the corresponding diagonal entry of $R$. This
sign correction removes the QR convention's bias and yields a Haar-distributed element of $O(d)$.

The rotated vector is:

$$
z = Ru
$$

### Proposition 1: Norm Preservation

Orthogonal matrices preserve Euclidean norms.

For any vector

$$
u \in \mathbb{R}^{d}
$$

and any orthogonal matrix satisfying

$$
R^TR = I,
$$

we have

$$
\|Ru\|_2^2
=
(Ru)^T(Ru)
=
u^TR^TRu
=
u^TIu
=
\|u\|_2^2.
$$

Therefore,

$$
\|Ru\|_2 = \|u\|_2.
$$

### Implication

Random rotations redistribute information across coordinates while preserving the total vector energy.

No coordinate becomes inherently more important than another.

## Proposition 2: Coordinate Distribution After Random Rotation

Let $u \in S^{d-1}$ be a unit vector on the hypersphere.

If

$$
R \sim \mathrm{Haar}(O(d)),
$$

then each coordinate of

$$
z = Ru
$$

converges in distribution to

$$
z_i
\overset{d\to\infty}{\sim}
\mathcal N
\left(
0,
\frac{1}{d}
\right).
$$

This result follows from concentration of measure on high-dimensional spheres.

### Expected Variance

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
\sqrt{\operatorname{Var}(z_i)}
=
\frac{1}{\sqrt d}.
$$

For

$$
d = 1536,
$$

we obtain

$$
\sigma
=
\frac{1}{\sqrt{1536}}
=
0.02552.
$$

### Implication

The coordinates become highly concentrated around zero.

Most values lie within

$$
[-4\sigma,4\sigma].
$$

For

$$
d=1536,
$$

this interval becomes approximately

$$
[-0.102,0.102].
$$

This concentration property is the fundamental reason scalar quantization becomes effective.

## Proposition 3: Quantization Error

Let

$$
Q(\cdot)
$$

be a scalar quantizer.

The quantized vector is

$$
\hat z = Q(z).
$$

The reconstruction error is

$$
e = z - \hat z.
$$

For a uniform quantizer with $L$ levels over the interval

$$
[a,b],
$$

the quantization step size is

$$
\Delta
=
\frac{b-a}{L-1}.
$$

The maximum quantization error satisfies

$$
|e_i|
\le
\frac{\Delta}{2}.
$$

## Proposition 4: Angular Preservation

Let

$$
u
$$

be the original normalized vector and

$$
\hat u
$$

its reconstruction.

Cosine similarity is defined as

$$
\cos(u,\hat u)
=
\frac
{u^T\hat u}
{\|u\|_2\|\hat u\|_2}.
$$

If the reconstruction error remains small,

$$
\|u-\hat u\|_2
\ll
\|u\|_2,
$$

then

$$
\cos(u,\hat u)
\approx
1.
$$

Therefore cosine similarity serves as a direct measure of geometric information preservation.

## Proposition 5: Isotropic Error Distribution

Because orthogonal rotations do not privilege any coordinate,

$$
z_i
\stackrel{d}{=}
z_j
$$

for all coordinates.

Consequently, quantization error should be approximately isotropic:

$$
\mathbb E[e_i^2]
\approx
\mathbb E[e_j^2]
$$

for all

$$
i,j.
$$

## References

### High-Dimensional Geometry

* Vershynin, R. (2018). *High-Dimensional Probability: An Introduction with Applications in Data Science.* Cambridge University Press.

* Ledoux, M. (2001). *The Concentration of Measure Phenomenon.* American Mathematical Society.

### Quantization Theory

* Gray, R. M., & Neuhoff, D. L. (1998). *Quantization.* IEEE Transactions on Information Theory.

* Cover, T. M., & Thomas, J. A. (2006). *Elements of Information Theory.* Wiley.

###  Vector Quantization

* TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate. ICLR 2026.
