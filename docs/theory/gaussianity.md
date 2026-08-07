# Gaussianity After Rotation

## The Central Claim

TurboQuant's central statistical claim is that after Haar-uniform random rotation,
the coordinates of any unit-norm vector become approximately Gaussian with variance
$1/d$. This follows from concentration of measure on high-dimensional spheres.

## Theoretical Basis

For $u \in S^{d-1}$ with $\|u\|_2 = 1$, and $R \sim \text{Haar}(O(d))$:

$$z = Ru, \quad z_i \xrightarrow{d \to \infty} \mathcal{N}(0, 1/d)$$

This is a consequence of the fact that the marginal distribution of a coordinate
on a high-dimensional sphere converges to a Gaussian.

## Experimental Validation

Phase 5 of the project (Gaussianity Analysis) validates this claim empirically:

- **Standard deviation** matches $1/\sqrt{d}$ across dimensions 128--3072 with
  sub-1% error.
- **Skewness** remains close to zero at all tested dimensions.
- **Excess kurtosis** approaches zero as dimension increases.
- **KS tests** support the Gaussian approximation.

## Practical Significance

The Gaussian approximation justifies:

1. Using a fixed-range quantizer scaled by $1/\sqrt{d}$.
2. Designing Lloyd-Max quantizers for the Gaussian source model.
3. Expecting consistent behavior across different input vector distributions.

## Limitations

- The result holds for normalized vectors on the sphere. Real embeddings may not
  be exactly unit-norm.
- Coordinates from the same vector are not statistically independent even when
  marginal distributions are Gaussian.
- Formal hypothesis tests with millions of coordinates can detect negligible
  deviations; effect sizes matter more than p-values.

See [Phase 5 - Theory Validation](../experiments/phase-05-theory.md) for full results.
