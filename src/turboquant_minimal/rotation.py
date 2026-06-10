import torch

class RandomRotation:
    def __init__(self, dim = 512, seed = None):
        generator = None

        if seed is not None:
            generator = torch.Generator()
            generator.manual_seed(seed)

        q, _ = torch.linalg.qr(torch.randn(dim, dim, generator=generator))

        self.matrix = q 

    def apply(self, x):
        return x @ self.matrix
    
    def inverse(self, x):
        return x @ self.matrix.T