import torch


def mse(x: torch.Tensor, y: torch.Tensor) -> float:
    return float(torch.mean((x - y) ** 2).item())


def cosine_similarity(x: torch.Tensor, y: torch.Tensor) -> float:
    return float(torch.nn.functional.cosine_similarity(x.unsqueeze(0), y.unsqueeze(0)).item())


def mean_cosine_similarity(x: torch.Tensor, y: torch.Tensor) -> float:
    """Return mean row-wise cosine similarity along the final dimension."""
    if x.shape != y.shape:
        raise ValueError("x and y must have the same shape")
    if x.ndim == 0:
        raise ValueError("x and y must have at least one dimension")
    similarities = torch.nn.functional.cosine_similarity(x, y, dim=-1)
    return float(torch.mean(similarities).item())


def relative_l2_error(x: torch.Tensor, y: torch.Tensor) -> float:
    denominator = torch.norm(x)
    if denominator == 0:
        raise ValueError("relative L2 error is undefined for a zero reference")
    return float((torch.norm(x - y) / denominator).item())
