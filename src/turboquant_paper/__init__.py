"""Paper-oriented TurboQuant codecs, quantizers, calibration, and index abstractions."""

from .beta_distribution import build_beta_lloyd_max, coordinate_pdf
from .calibration import build_tq_quantizer, fit_norm_correction_scale
from .codec import CodecResult, TurboQuantCodec, TurboQuantPlusCodec
from .index import CompressedVector, TurboQuantIndex
from .lloyd_max import LloydMaxQuantizer
from .quantizer import (
    build_gaussian_lloyd_max_quantizer,
    build_turboquant_quantizer,
    build_uniform_quantizer,
)
from .renorm import apply_scale, normalize_vector
from .rotation import RandomRotation

__all__ = [
    "LloydMaxQuantizer",
    "RandomRotation",
    "TurboQuantCodec",
    "TurboQuantPlusCodec",
    "TurboQuantIndex",
    "CompressedVector",
    "CodecResult",
    "build_uniform_quantizer",
    "build_gaussian_lloyd_max_quantizer",
    "build_turboquant_quantizer",
    "build_tq_quantizer",
    "build_beta_lloyd_max",
    "coordinate_pdf",
    "fit_norm_correction_scale",
    "normalize_vector",
    "apply_scale",
]
