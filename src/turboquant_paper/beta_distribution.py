from __future__ import annotations

import math

import torch

from .lloyd_max import LloydMaxQuantizer


def coordinate_pdf(values: torch.Tensor, dims: int) -> torch.Tensor:
    """Return the exact coordinate density for a unit vector on S^{d-1}."""
    if dims < 2:
        raise ValueError("dims must be at least 2")
    values = torch.as_tensor(values, dtype=torch.float32)
    support = values.abs() <= 1.0

    alpha = 0.5 * (dims - 3)
    log_coef = torch.lgamma(torch.tensor(dims / 2.0)) - 0.5 * math.log(math.pi)
    log_coef -= torch.lgamma(torch.tensor((dims - 1) / 2.0))

    pdf = torch.zeros_like(values, dtype=torch.float32)
    if torch.any(support):
        pdf[support] = torch.exp(log_coef) * torch.pow(1.0 - values[support] ** 2, alpha)

    return pdf


def build_beta_lloyd_max(
    *,
    bits: int,
    dims: int,
    min_val: float,
    max_val: float,
    grid_size: int = 8192,
    max_iter: int = 100,
    tol: float = 1e-6,
) -> LloydMaxQuantizer:
    """Fit a Lloyd-Max quantizer using the spherical coordinate density."""
    if grid_size < 2:
        raise ValueError("grid_size must be at least 2")
    grid = torch.linspace(min_val, max_val, grid_size)
    weights = coordinate_pdf(grid, dims)
    quantizer = LloydMaxQuantizer(bits, min_val, max_val, source="beta")
    quantizer.fit_from_samples(
        grid,
        max_iter=max_iter,
        tol=tol,
        sample_weights=weights,
    )
    return quantizer
