# Random Orthogonal Rotation

## Why Rotation?

After normalization, a vector lies on the unit hypersphere $S^{d-1}$. Its coordinates
are not independent -- they are constrained by the unit-norm condition. Direct scalar
quantization of these coordinates would waste codebook levels on correlated structure.

A random orthogonal rotation breaks this structure. By applying $R \in O(d)$ sampled
from the Haar distribution, the coordinates of the rotated vector become approximately
independent and identically distributed.

## Geometric Intuition

![Conceptual sketch of random rotation spreading vector energy across coordinates](../assets/figures/concept-random-rotation.png)

This sketch is an intuition aid rather than an experimental artifact from the
repository. The key idea is that orthogonal rotation preserves vector geometry
while redistributing coordinate energy more evenly, which is exactly the effect
the later quantization experiments probe empirically.

## Haar Distribution

The implementation obtains a Haar-distributed orthogonal matrix by:

1. Generating a random $d \times d$ Gaussian matrix $G$.
2. Computing the QR decomposition $G = QR$.
3. Correcting the sign: multiply each column of $Q$ by the sign of the corresponding
   diagonal entry of $R$.

This sign correction removes the QR convention's bias and yields a
Haar-distributed element of $O(d)$.

## Key Properties

**Norm preservation:** $\|Ru\|_2 = \|u\|_2$ for any orthogonal matrix $R$.

**Coordinate distribution:** For $u \in S^{d-1}$ and $R \sim \text{Haar}(O(d))$,
each coordinate of $z = Ru$ converges in distribution to $\mathcal{N}(0, 1/d)$ as
$d \to \infty$.

**Variance:** $\text{Var}(z_i) = 1/d$, so $\sigma = 1/\sqrt{d}$.

## Geometry Preservation

![Rotation-preservation geometry sketch](../assets/figures/concept-rotation-geometry.png)

This second sketch highlights the invariant that matters most for the project:
orthogonal maps preserve norms, angles, and dot products. In the repository's
pipeline, that means rotation can change coordinate marginals without changing
the underlying similarity structure of the vector before quantization.

## Practical Implications

For $d = 1536$, the expected coordinate standard deviation is $1/\sqrt{1536} \approx
0.0255$. Most values lie within $[-4\sigma, 4\sigma] \approx [-0.102, 0.102]$. This
concentration is the fundamental reason scalar quantization becomes effective.

## Empirical Scale Check

![Phase 3 empirical versus theoretical coordinate standard deviation](../assets/figures/phase-03-dimension-gaussianity.png)

The x-axis is dimension and the y-axis is coordinate standard deviation. The
empirical rotated-coordinate curve lies almost exactly on top of the theoretical
`1/sqrt(d)` curve across the archived sweep, which is the scale assumption used
by the dimension-aware quantizer ranges in this repository.

## Experimental Validation

See [Phase 1 - Rotation Analysis](../experiments/phase-01-rotation.md) and
[Phase 5 - Gaussianity Analysis](../experiments/phase-05-theory.md).
