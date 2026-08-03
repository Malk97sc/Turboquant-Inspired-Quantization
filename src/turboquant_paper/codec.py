from __future__ import annotations

from dataclasses import dataclass

import torch

from common.quantization import ScalarQuantizer
from common.rotation import RandomRotation

from .quantizer import (
    build_gaussian_lloyd_max_quantizer,
    build_turboquant_quantizer,
    build_uniform_quantizer,
)
from .renorm import apply_scale, normalize_vector


@dataclass(slots=True)
class CodecResult:
    codes: torch.Tensor
    reconstructed: torch.Tensor


class TurboQuantCodec:
    """Paper-oriented codec with selectable source-matched scalar quantizers."""

    def __init__(
        self,
        *,
        dim: int,
        bits: int,
        quantizer: ScalarQuantizer | None = None,
        rotation_seed: int = 42,
    ) -> None:
        if dim <= 0:
            raise ValueError("dim must be positive")
        if not 1 <= bits <= 8:
            raise ValueError("bits must be between 1 and 8")
        self.dim = int(dim)
        self.bits = int(bits)
        self.rotation = RandomRotation(dim=self.dim, seed=rotation_seed)
        self.quantizer: ScalarQuantizer = quantizer or build_turboquant_quantizer(
            bits=self.bits, dims=self.dim
        )

    @classmethod
    def uniform(cls, *, dim: int, bits: int, rotation_seed: int = 42) -> TurboQuantCodec:
        return cls(
            dim=dim,
            bits=bits,
            quantizer=build_uniform_quantizer(bits=bits, dims=dim),
            rotation_seed=rotation_seed,
        )

    @classmethod
    def lloyd_max(cls, *, dim: int, bits: int, rotation_seed: int = 42) -> TurboQuantCodec:
        return cls(
            dim=dim,
            bits=bits,
            quantizer=build_gaussian_lloyd_max_quantizer(bits=bits, dims=dim),
            rotation_seed=rotation_seed,
        )

    @classmethod
    def turboquant(cls, *, dim: int, bits: int, rotation_seed: int = 42) -> TurboQuantCodec:
        return cls(dim=dim, bits=bits, rotation_seed=rotation_seed)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        unit = normalize_vector(x)
        rotated = self.rotation.apply(unit)
        return self.quantizer.encode(rotated)

    def decode(self, codes: torch.Tensor, *, norm_scale: float | None = None) -> torch.Tensor:
        rotated = self.quantizer.decode(codes)
        reconstructed = self.rotation.inverse(rotated)
        if norm_scale is not None:
            reconstructed = apply_scale(reconstructed, norm_scale)
        return reconstructed

    def reconstruct(self, x: torch.Tensor, *, norm_scale: float | None = None) -> CodecResult:
        codes = self.encode(x)
        return CodecResult(codes=codes, reconstructed=self.decode(codes, norm_scale=norm_scale))


class TurboQuantPlusCodec(TurboQuantCodec):
    """TurboQuant codec that applies a calibrated global decode scale."""

    def __init__(
        self,
        *,
        dim: int,
        bits: int,
        rotation_seed: int = 42,
        norm_scale: float = 1.0,
    ) -> None:
        super().__init__(dim=dim, bits=bits, rotation_seed=rotation_seed)
        self.norm_scale = float(norm_scale)

    def decode(self, codes: torch.Tensor, *, norm_scale: float | None = None) -> torch.Tensor:
        return super().decode(
            codes,
            norm_scale=self.norm_scale if norm_scale is None else norm_scale,
        )
