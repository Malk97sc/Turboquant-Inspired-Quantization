# Scalar Quantization

## Overview

After rotation, each coordinate is quantized independently using a scalar quantizer.
The choice of quantizer determines the distortion-rate trade-off.

## Quantization Intuition

![Conceptual sketch of vector-to-codebook scalar quantization](../assets/figures/concept-quantizer-codebook.jpeg)

This sketch is a conceptual aid. A high-dimensional vector is presented to a
quantizer, which maps each coordinate to one entry in a discrete scalar
codebook. The repository's experiments then compare how different codebook
designs change distortion at fixed bit budgets.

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

## TurboQuant-Inspired Quantization

The implemented TurboQuant-inspired spherical-density quantizer uses the
pipeline:

$$z \to Q_{\text{spherical}}(z) \to \hat{z} \to R^T \hat{z}$$

With optional global norm calibration (Norm-Calibrated TurboQuant).

## Why Level Placement Matters

![Phase 4 reconstruction levels at 4 bits](../assets/figures/phase-04-reconstruction-levels.png)

The x-axis is code index and the y-axis is the decoded reconstruction value.
Uniform quantizers spread levels evenly, while Lloyd-Max pulls more levels
toward the origin where the Gaussian mass is concentrated. That is the
mechanism behind the low-rate distortion gap.

## Empirical Rate-Distortion Comparison

![Phase 4 quantizer rate-distortion comparison](../assets/figures/phase-04-rate-distortion.png)

At 2 to 4 bits, the fixed-range uniform baseline sits clearly above the
optimized-uniform and Lloyd-Max alternatives. By 8 bits the curves nearly
coincide, showing that the value of non-uniform design is strongest at low
rates.

## Experimental Comparison

See [Phase 4 - Quantizer Comparison](../experiments/phase-04-quantizers.md).
