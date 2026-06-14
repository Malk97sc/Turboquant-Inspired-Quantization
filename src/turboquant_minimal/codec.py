import torch

from .rotation import RandomRotation
from .quantizer import UniformQuantizer

import math

class MinTurboQuant:
    def __init__(self, dim = 512, n_bits = 4, seed = None, show_stats = False):
        self.rotation = RandomRotation(dim, seed)

        sigma = 1.0 / math.sqrt(dim)

        min_val = -4 * sigma
        max_val =  4 * sigma

        self.quantizer = UniformQuantizer(n_bits, min_val, max_val)
        self.show_stats = show_stats

    def encode(self, x):
        unit = x / torch.norm(x)
        rotated = self.rotation.apply(unit)
        self.last_rotated = rotated

        if self.show_stats:
            print("mean:", rotated.mean().item())
            print("std:", rotated.std().item())
            print("min:", rotated.min().item())
            print("max:", rotated.max().item())

        quantized = self.quantizer.encode(rotated)
        return quantized
    
    def decode(self, codes):
        rotated = self.quantizer.decode(codes)
        unit = self.rotation.inverse(rotated)
        return unit
