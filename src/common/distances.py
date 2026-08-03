from __future__ import annotations

import torch


def inner_product_scores(
    query: torch.Tensor,
    codes: torch.Tensor,
    reconstruction_levels: torch.Tensor,
    rotation_matrix: torch.Tensor,
) -> torch.Tensor:
    """Compute asymmetric inner products without decoding the database matrix."""
    if query.ndim not in (1, 2):
        raise ValueError("query must be a vector or a matrix")
    if codes.ndim != 2:
        raise ValueError("codes must be a two-dimensional matrix")
    if codes.is_floating_point() or codes.dtype == torch.bool:
        raise TypeError("codes must use an integer dtype")
    if codes.numel() and (
        torch.any(codes < 0) or torch.any(codes >= reconstruction_levels.numel())
    ):
        raise ValueError("codes contain a value outside the reconstruction levels")
    if rotation_matrix.shape != (codes.shape[1], codes.shape[1]):
        raise ValueError("rotation matrix and code dimension do not match")

    queries = query.unsqueeze(0) if query.ndim == 1 else query
    if queries.shape[1] != codes.shape[1]:
        raise ValueError("query and code dimensions do not match")

    device = queries.device
    dtype = queries.dtype
    rotated_queries = queries @ rotation_matrix.to(device=device, dtype=dtype)
    levels = reconstruction_levels.to(device=device, dtype=dtype)
    device_codes = codes.to(device=device, dtype=torch.long)
    scores = torch.zeros(
        (queries.shape[0], codes.shape[0]),
        device=device,
        dtype=dtype,
    )
    for coordinate in range(codes.shape[1]):
        database_values = levels[device_codes[:, coordinate]]
        scores.add_(rotated_queries[:, coordinate : coordinate + 1] * database_values)
    return scores.squeeze(0) if query.ndim == 1 else scores


def top_k_inner_product(
    query: torch.Tensor,
    codes: torch.Tensor,
    reconstruction_levels: torch.Tensor,
    rotation_matrix: torch.Tensor,
    *,
    k: int,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Return top-k asymmetric inner-product scores and database indices."""
    if k <= 0 or k > codes.shape[0]:
        raise ValueError("k must be between 1 and the number of database vectors")
    return torch.topk(
        inner_product_scores(query, codes, reconstruction_levels, rotation_matrix),
        k=k,
        dim=-1,
    )
