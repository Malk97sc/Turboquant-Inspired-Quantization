# Scalar Quantization

## Overview

After rotation, each coordinate is quantized independently using a scalar quantizer.
The choice of quantizer determines the distortion-rate trade-off.

## Uniform Quantization

A uniform quantizer maps each coordinate to one of $L = 2^b$ evenly spaced
reconstruction levels over a range $[a, b]$:

$$\Delta = \frac{b - a}{L - 1}$$

$$\hat{z}_i = \text{round}\left(\frac{z_i - a}{\Delta}\right) \cdot \Delta + a$$

The maximum per-coordinate error is $\Delta/2$.

**Optimized Uniform:** The range can be chosen analytically by minimizing expected
MSE under the Gaussian assumption. This produces a narrower range at low bitrates,
avoiding wasted levels on distribution tails.

## Lloyd-Max Quantization

For a known source distribution (Gaussian), the Lloyd-Max algorithm finds
reconstruction levels and decision boundaries that minimize MSE. This is the
optimal scalar quantizer for the assumed distribution.

The project implements Gaussian-fitted Lloyd-Max quantizers at various bitrates.

## Spherical-Density Quantization

The TurboQuant paper proposes a quantization scheme based on the spherical-coordinate
density (a Beta-like distribution). After rotation, coordinates on the unit sphere
follow this density rather than exactly Gaussian.

## TurboQuant Quantization

The full TurboQuant quantizer uses the spherical-density model with the pipeline:

$$z \to Q_{\text{spherical}}(z) \to \hat{z} \to R^T \hat{z}$$

With optional global norm calibration (TurboQuant+).

## Experimental Comparison

See [Phase 4 - Quantizer Comparison](../experiments/phase-04-quantizers.md).
