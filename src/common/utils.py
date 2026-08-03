from __future__ import annotations

import random

import numpy as np
import torch


def normalize_vectors(vectors: torch.Tensor, *, eps: float = 1e-12) -> torch.Tensor:
    """Normalize vectors along the final dimension while keeping zero rows finite."""
    if vectors.ndim == 0:
        raise ValueError("vectors must have at least one dimension")
    if eps <= 0:
        raise ValueError("eps must be positive")

    norms = torch.linalg.vector_norm(vectors, dim=-1, keepdim=True)
    safe_norms = torch.where(norms > eps, norms, torch.ones_like(norms))
    return vectors / safe_norms


def seed_everything(seed: int) -> None:
    """Seed Python, NumPy, and PyTorch for reproducible CPU experiments."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
