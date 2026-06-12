import torch

def mse(x: torch.Tensor, y: torch.Tensor) -> float:
    return torch.mean((x - y) ** 2).item()

def cosine_similarity(x: torch.Tensor, y: torch.Tensor) -> float:
    return torch.nn.functional.cosine_similarity(x.unsqueeze(0), y.unsqueeze(0)).item()

def relative_l2_error(x: torch.Tensor, y: torch.Tensor) -> float:
    return (torch.norm(x - y) / torch.norm(x)).item()