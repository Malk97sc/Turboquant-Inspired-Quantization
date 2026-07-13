from __future__ import annotations

import math

from turboquant_minimal.quantizer import UniformQuantizer

from .beta_distribution import build_beta_lloyd_max
from .lloyd_max import LloydMaxQuantizer


def build_uniform_quantizer(*, bits: int, dims: int) -> UniformQuantizer:
    sigma = 1.0 / math.sqrt(dims)
    return UniformQuantizer(bits=bits, min_val=-4.0 * sigma, max_val=4.0 * sigma)


def build_gaussian_lloyd_max_quantizer(*, bits: int, dims: int) -> LloydMaxQuantizer:
    sigma = 1.0 / math.sqrt(dims)
    return LloydMaxQuantizer.from_gaussian(
        bits=bits,
        sigma=sigma,
        min_val=-4.0 * sigma,
        max_val=4.0 * sigma,
        grid_size=4096,
        max_iter=80,
        tol=1e-7,
    )


def build_turboquant_quantizer(*, bits: int, dims: int) -> LloydMaxQuantizer:
    sigma = 1.0 / math.sqrt(dims)
    return build_beta_lloyd_max(
        bits=bits,
        dims=dims,
        min_val=-4.0 * sigma,
        max_val=4.0 * sigma,
        grid_size=4096,
        max_iter=80,
        tol=1e-7,
    )
