import logging
import math

import torch

from common.quantization import ScalarQuantizer, UniformQuantizer
from common.rotation import RandomRotation
from common.utils import normalize_vectors

LOGGER = logging.getLogger(__name__)


class MinTurboQuant:
    """Educational normalize-rotate-quantize codec for vectors and batches."""

    def __init__(
        self,
        dim: int = 512,
        n_bits: int = 4,
        seed: int | None = None,
        show_stats: bool = False,
        quantizer: ScalarQuantizer | None = None,
    ) -> None:
        if dim <= 0:
            raise ValueError("dim must be positive")
        self.rotation = RandomRotation(dim, seed)

        sigma = 1.0 / math.sqrt(dim)
        self.quantizer: ScalarQuantizer

        if quantizer is None:
            min_val = -4 * sigma
            max_val = 4 * sigma
            self.quantizer = UniformQuantizer(n_bits, min_val, max_val)
        else:
            self.quantizer = quantizer

        self.show_stats = show_stats
        self.n_bits = self.quantizer.bits
        self.dim = dim
        self.last_rotated: torch.Tensor | None = None

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """Normalize, rotate, and quantize one vector or a batch of vectors."""
        unit = normalize_vectors(x)
        rotated = self.rotation.apply(unit)
        self.last_rotated = rotated

        if self.show_stats:
            LOGGER.info(
                "rotated coordinates: mean=%g std=%g min=%g max=%g",
                rotated.mean().item(),
                rotated.std().item(),
                rotated.min().item(),
                rotated.max().item(),
            )

        quantized = self.quantizer.encode(rotated)
        return quantized

    def decode(self, codes: torch.Tensor) -> torch.Tensor:
        """Decode codes and invert the shared random rotation."""
        rotated = self.quantizer.decode(codes)
        return self.rotation.inverse(rotated)
