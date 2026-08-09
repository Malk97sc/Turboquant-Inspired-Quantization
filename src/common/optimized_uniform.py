from __future__ import annotations

import math

import torch

from common.quantization import UniformQuantizer


def _gaussian_uniform_mse(
    bits: int,
    clipping_factor: float,
    *,
    sigma: float,
    n_samples: int = 2_000_000,
) -> float:
    """Estimate MSE for a zero-mean Gaussian N(0, sigma^2) quantized uniformly.

    Uses a fixed Monte Carlo sample shared across clipping_factor evaluations
    so that comparisons are deterministic for a given number of samples.
    """
    if bits <= 0 or bits > 8:
        raise ValueError("bits must be between 1 and 8")
    if clipping_factor <= 0:
        return float("inf")
    if sigma <= 0 or not math.isfinite(sigma):
        raise ValueError("sigma must be finite and positive")

    generator = torch.Generator().manual_seed(20250301)
    samples = torch.randn(n_samples, generator=generator) * sigma

    min_val = -clipping_factor * sigma
    max_val = clipping_factor * sigma

    clipped = torch.clamp(samples, min_val, max_val)
    scaled = (clipped - min_val) / (max_val - min_val)
    levels = 1 << bits
    codes = torch.round(scaled * (levels - 1)).clamp(0, levels - 1)
    reconstructed = (codes.float() / (levels - 1)) * (max_val - min_val) + min_val

    return float(torch.mean((samples - reconstructed) ** 2).item())


def optimize_uniform_range(
    *,
    bits: int,
    sigma: float,
    candidates: int = 80,
    min_clip: float = 0.5,
    max_clip: float = 6.0,
) -> float:
    """Return the clipping factor that minimizes MSE for a Gaussian N(0, sigma^2).

    Searches a grid of `candidates` clipping factors in [min_clip, max_clip].
    At 1 bit, extends the lower bound to 0.2 since very narrow ranges may help.
    """
    if not 1 <= bits <= 8:
        raise ValueError("bits must be between 1 and 8")
    if sigma <= 0 or not math.isfinite(sigma):
        raise ValueError("sigma must be finite and positive")

    if bits == 1:
        min_clip = 0.2

    factors = torch.linspace(min_clip, max_clip, candidates)
    best_factor = float(min_clip)
    best_mse = float("inf")

    for factor in factors:
        mse = _gaussian_uniform_mse(bits, float(factor), sigma=sigma)
        if mse < best_mse:
            best_mse = mse
            best_factor = float(factor)

    return best_factor


def build_optimized_uniform_quantizer(
    *,
    bits: int,
    dims: int,
    candidates: int = 80,
) -> UniformQuantizer:
    """Construct a uniform quantizer with analytically optimized clipping range.

    The range is [-alpha * sigma, alpha * sigma] where alpha is chosen to minimize
    expected MSE for a zero-mean Gaussian with the theoretical per-coordinate
    variance sigma^2 = 1 / dims.

    This produces a stronger baseline than the fixed 4-sigma range, especially at
    low bitrates where narrow ranges avoid wasting quantization levels on the tails.
    """
    sigma = 1.0 / math.sqrt(dims)
    optimal_factor = optimize_uniform_range(
        bits=bits,
        sigma=sigma,
        candidates=candidates,
    )
    return UniformQuantizer(
        bits=bits,
        min_val=-optimal_factor * sigma,
        max_val=optimal_factor * sigma,
    )
