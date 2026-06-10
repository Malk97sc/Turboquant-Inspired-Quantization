import torch 

class UniformQuantizer:
    def __init__(self, bits = 8, min_val = -0.1, max_val = 0.1):
        self.bits = bits
        self.levels = 2 ** bits
        self.min_val = min_val
        self.max_val = max_val

    def encode(self, x):
        """Quantizes the input tensor x to the specified number of bits."""
        x = torch.clamp(x, self.min_val, self.max_val)
        scaled = ((x - self.min_val) / (self.max_val - self.min_val))

        codes = torch.floor(scaled * (self.levels - 1))
        codes = torch.clamp(codes, 0, self.levels - 1)

        return codes.to(torch.uint8)
    
    def decode(self, codes):
        """Dequantizes the input tensor of codes back to the original range."""
        codes = codes.float()
        x = codes / (self.levels - 1) * (self.max_val - self.min_val) + self.min_val
        return x