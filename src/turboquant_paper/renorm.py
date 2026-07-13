from __future__ import annotations

import torch


def normalize_vector(x: torch.Tensor, *, eps: float = 1e-12) -> torch.Tensor:
    """Normalize one vector or a batch of vectors along the last dimension."""
    norms = torch.linalg.vector_norm(x, dim=-1, keepdim=True).clamp_min(eps)
    return x / norms


def apply_scale(x: torch.Tensor, scale: float) -> torch.Tensor:
    return x * float(scale)
