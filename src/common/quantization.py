from __future__ import annotations

import math
from typing import Protocol

import torch

from .types import JSONObject


class ScalarQuantizer(Protocol):
    bits: int
    levels: int

    def encode(self, values: torch.Tensor) -> torch.Tensor: ...

    def decode(self, codes: torch.Tensor) -> torch.Tensor: ...

    def reconstruction_levels(self) -> torch.Tensor: ...


class UniformQuantizer:
    """Uniform scalar quantizer over an explicit finite interval."""

    def __init__(self, bits: int, min_val: float, max_val: float) -> None:
        if not 1 <= bits <= 8:
            raise ValueError("bits must be between 1 and 8")
        if not math.isfinite(min_val) or not math.isfinite(max_val) or min_val >= max_val:
            raise ValueError("min_val and max_val must be finite and strictly increasing")

        self.bits = bits
        self.levels = 1 << bits
        self.min_val = float(min_val)
        self.max_val = float(max_val)

    def encode(self, values: torch.Tensor) -> torch.Tensor:
        """Quantize values, clipping inputs outside the configured interval."""
        if not torch.isfinite(values).all():
            raise ValueError("values must be finite")
        clipped = torch.clamp(values, self.min_val, self.max_val)
        scaled = (clipped - self.min_val) / (self.max_val - self.min_val)
        codes = torch.round(scaled * (self.levels - 1))
        return torch.clamp(codes, 0, self.levels - 1).to(torch.uint8)

    def decode(self, codes: torch.Tensor) -> torch.Tensor:
        """Map integer codes to uniformly spaced reconstruction levels."""
        if codes.is_floating_point() or codes.dtype == torch.bool:
            raise TypeError("codes must use an integer dtype")
        integer_codes = codes.to(dtype=torch.long)
        if integer_codes.numel() and (
            torch.any(integer_codes < 0) or torch.any(integer_codes >= self.levels)
        ):
            raise ValueError("codes contain a value outside the quantizer range")
        return (
            integer_codes.to(dtype=torch.float32)
            / (self.levels - 1)
            * (self.max_val - self.min_val)
            + self.min_val
        )

    def reconstruction_levels(self) -> torch.Tensor:
        return self.decode(torch.arange(self.levels))

    def decision_boundaries(self) -> torch.Tensor:
        levels = self.reconstruction_levels()
        midpoints = 0.5 * (levels[:-1] + levels[1:])
        return torch.cat(
            (
                torch.tensor([self.min_val], dtype=levels.dtype),
                midpoints,
                torch.tensor([self.max_val], dtype=levels.dtype),
            )
        )

    def to_dict(self) -> JSONObject:
        return {
            "type": "uniform",
            "bits": self.bits,
            "levels": self.levels,
            "min_val": self.min_val,
            "max_val": self.max_val,
            "reconstruction_levels": self.reconstruction_levels().tolist(),
            "decision_boundaries": self.decision_boundaries().tolist(),
        }
