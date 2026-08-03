from __future__ import annotations

import torch

from common.utils import normalize_vectors


def normalize_vector(x: torch.Tensor, *, eps: float = 1e-12) -> torch.Tensor:
    """Normalize one vector or a batch of vectors along the last dimension."""
    return normalize_vectors(x, eps=eps)


def apply_scale(x: torch.Tensor, scale: float) -> torch.Tensor:
    return x * float(scale)
