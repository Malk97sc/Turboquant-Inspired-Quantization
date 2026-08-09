# Rate-Distortion Theory

## The Trade-off

Scalar quantization trades reconstruction fidelity for storage efficiency. The
rate-distortion function describes the minimum achievable distortion at a given
bitrate.

For a uniform quantizer with $b$ bits per coordinate:

- **Levels:** $L = 2^b$
- **Step size:** $\Delta = (b - a) / (L - 1)$
- **Maximum error:** $\Delta/2$ per coordinate
- **Bits per vector:** $d \times b$

## Expected Behavior

As bitrate increases:
- MSE decreases approximately exponentially.
- Cosine similarity approaches 1.0.
- Code utilization increases.
- Compression ratio decreases.

As dimension increases:
- Per-coordinate variance decreases ($1/d$).
- Codebook coverage improves (more coordinates to distribute).
- Per-coordinate error decreases.
- Cosine similarity remains approximately dimension-invariant.

## Experimental Validation

The project characterizes rate-distortion behavior in:

- [Phase 2 - Bitwidth Study](../experiments/phase-02-bitwidth.md): MSE vs bitrate
  at fixed dimension.
- [Phase 3 - Dimension Scaling](../experiments/phase-03-dimension.md): Distortion
  vs dimension at fixed bitrate.
- [Phase 4 - Quantizer Comparison](../experiments/phase-04-quantizers.md):
  Quantizer-specific rate-distortion curves.

## Key Finding

5-bit quantization provides a strong balance between quality and compression.
Source-matched non-uniform quantization (Lloyd-Max, spherical-density) substantially
outperforms uniform quantization at low bitrates (2--4 bits).
