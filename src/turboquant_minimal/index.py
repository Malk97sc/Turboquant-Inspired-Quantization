from __future__ import annotations

import torch

from common.distances import top_k_inner_product
from common.utils import normalize_vectors

from .codec import MinTurboQuant


class MinTurboQuantIndex:
    """Small exact-search index over scalar-quantized database vectors."""

    def __init__(self, codec: MinTurboQuant) -> None:
        self.codec = codec
        self.codes: torch.Tensor | None = None

    def add(self, vectors: torch.Tensor) -> None:
        if vectors.ndim != 2 or vectors.shape[0] == 0 or vectors.shape[1] != self.codec.dim:
            raise ValueError(f"vectors must have shape (n, {self.codec.dim})")
        self.codes = self.codec.encode(vectors)

    def search(self, queries: torch.Tensor, *, k: int) -> tuple[torch.Tensor, torch.Tensor]:
        if self.codes is None:
            raise RuntimeError("add vectors before searching")
        normalized_queries = normalize_vectors(queries)
        return top_k_inner_product(
            normalized_queries,
            self.codes,
            self.codec.quantizer.reconstruction_levels(),
            self.codec.rotation.matrix,
            k=k,
        )

    def reconstruct(self) -> torch.Tensor:
        if self.codes is None:
            raise RuntimeError("add vectors before reconstruction")
        return self.codec.decode(self.codes)
