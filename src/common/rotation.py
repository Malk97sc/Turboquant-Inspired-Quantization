from __future__ import annotations

import torch


class RandomRotation:
    """A reproducible Haar-uniform orthogonal transform."""

    def __init__(self, dim: int, seed: int | None = None) -> None:
        if dim <= 0:
            raise ValueError("dim must be positive")

        generator: torch.Generator | None = None
        if seed is not None:
            generator = torch.Generator()
            generator.manual_seed(seed)

        matrix, triangular = torch.linalg.qr(torch.randn(dim, dim, generator=generator))
        signs = torch.sign(torch.diagonal(triangular))
        signs[signs == 0] = 1

        self.dim = dim
        self.seed = seed
        self.matrix = matrix * signs

    def apply(self, vectors: torch.Tensor) -> torch.Tensor:
        """Apply the rotation along the final tensor dimension."""
        self._validate(vectors)
        matrix = self.matrix.to(device=vectors.device, dtype=vectors.dtype)
        result: torch.Tensor = vectors @ matrix
        return result

    def inverse(self, vectors: torch.Tensor) -> torch.Tensor:
        """Apply the inverse rotation along the final tensor dimension."""
        self._validate(vectors)
        matrix = self.matrix.to(device=vectors.device, dtype=vectors.dtype)
        result: torch.Tensor = vectors @ matrix.T
        return result

    def _validate(self, vectors: torch.Tensor) -> None:
        if vectors.ndim == 0 or vectors.shape[-1] != self.dim:
            raise ValueError(f"expected vectors with final dimension {self.dim}")
        if not vectors.is_floating_point():
            raise TypeError("vectors must use a floating-point dtype")
