from __future__ import annotations

from dataclasses import dataclass

import torch

from .codec import TurboQuantCodec
from .renorm import normalize_vector


@dataclass(slots=True)
class CompressedVector:
    codes: torch.Tensor
    norm_scale: float


class TurboQuantIndex:
    """Compression facade for the paper-oriented codec."""

    def __init__(self, codec: TurboQuantCodec):
        self.codec = codec

    def compress(self, x: torch.Tensor, *, norm_scale: float | None = None) -> CompressedVector:
        codes = self.codec.encode(x)
        scale = 1.0 if norm_scale is None else float(norm_scale)
        return CompressedVector(codes=codes, norm_scale=scale)

    def decompress(self, compressed: CompressedVector) -> torch.Tensor:
        return self.codec.decode(compressed.codes, norm_scale=compressed.norm_scale)

    def normalize(self, x: torch.Tensor) -> torch.Tensor:
        return normalize_vector(x)
