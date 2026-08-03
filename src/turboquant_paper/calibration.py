from __future__ import annotations

import torch

from .beta_distribution import build_beta_lloyd_max
from .lloyd_max import LloydMaxQuantizer


def build_tq_quantizer(
    *,
    bits: int,
    dims: int,
    min_val: float,
    max_val: float,
) -> LloydMaxQuantizer:
    """Build the paper-style scalar quantizer for TurboQuant."""
    return build_beta_lloyd_max(
        bits=bits,
        dims=dims,
        min_val=min_val,
        max_val=max_val,
    )


def fit_norm_correction_scale(
    originals: torch.Tensor,
    reconstructions: torch.Tensor,
    *,
    eps: float = 1e-12,
) -> float:
    """Fit a scalar correction that best aligns reconstructed vectors to originals."""
    originals = originals.to(dtype=torch.float32)
    reconstructions = reconstructions.to(dtype=torch.float32)
    if originals.shape != reconstructions.shape:
        raise ValueError("originals and reconstructions must have the same shape")
    if originals.numel() == 0:
        raise ValueError("calibration tensors must not be empty")

    numerator = torch.sum(originals * reconstructions).item()
    denominator = torch.sum(reconstructions * reconstructions).item()
    if denominator <= eps:
        return 1.0
    return float(numerator / denominator)
