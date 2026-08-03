from __future__ import annotations

import math
from dataclasses import dataclass

import torch


@dataclass(slots=True)
class LloydMaxFitState:
    centroids: torch.Tensor
    boundaries: torch.Tensor
    iterations: int
    converged: bool
    distortions: tuple[float, ...]


class LloydMaxQuantizer:
    """Scalar Lloyd-Max quantizer fitted from a Gaussian density or weighted samples."""

    def __init__(
        self,
        bits: int,
        min_val: float,
        max_val: float,
        *,
        centroids: torch.Tensor | None = None,
        boundaries: torch.Tensor | None = None,
        source: str = "learned",
    ):
        if not 1 <= bits <= 16:
            raise ValueError("bits must be between 1 and 16")
        if not math.isfinite(min_val) or not math.isfinite(max_val) or min_val >= max_val:
            raise ValueError("min_val and max_val must be finite and strictly increasing")
        self.bits = int(bits)
        self.levels = 1 << self.bits
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.source = source

        if centroids is None:
            centroids = torch.linspace(self.min_val, self.max_val, self.levels)
        self.centroids = centroids.to(dtype=torch.float32).clone()

        if boundaries is None:
            boundaries = self._centroids_to_boundaries(self.centroids)
        self.boundaries = boundaries.to(dtype=torch.float32).clone()

        self.fit_state: LloydMaxFitState | None = None

    @classmethod
    def from_gaussian(
        cls,
        *,
        bits: int,
        sigma: float,
        min_val: float | None = None,
        max_val: float | None = None,
        grid_size: int = 8192,
        max_iter: int = 100,
        tol: float = 1e-6,
    ) -> LloydMaxQuantizer:
        if sigma <= 0 or not math.isfinite(sigma):
            raise ValueError("sigma must be finite and positive")
        min_val = float(-4.0 * sigma if min_val is None else min_val)
        max_val = float(4.0 * sigma if max_val is None else max_val)
        quantizer = cls(bits, min_val, max_val, source="gaussian")
        quantizer.fit_gaussian(
            sigma=sigma,
            grid_size=grid_size,
            max_iter=max_iter,
            tol=tol,
        )
        return quantizer

    @classmethod
    def from_samples(
        cls,
        samples: torch.Tensor,
        *,
        bits: int,
        min_val: float,
        max_val: float,
        max_iter: int = 100,
        tol: float = 1e-6,
        sample_weights: torch.Tensor | None = None,
    ) -> LloydMaxQuantizer:
        quantizer = cls(bits, min_val, max_val, source="learned")
        quantizer.fit_from_samples(
            samples,
            max_iter=max_iter,
            tol=tol,
            sample_weights=sample_weights,
        )
        return quantizer

    def fit_gaussian(
        self,
        *,
        sigma: float,
        grid_size: int = 8192,
        max_iter: int = 100,
        tol: float = 1e-6,
    ) -> LloydMaxFitState:
        if sigma <= 0 or not math.isfinite(sigma):
            raise ValueError("sigma must be finite and positive")
        grid = torch.linspace(self.min_val, self.max_val, grid_size)
        weights = torch.exp(-0.5 * (grid / sigma) ** 2)
        return self._fit_weighted(grid, weights, max_iter=max_iter, tol=tol)

    def fit_from_samples(
        self,
        samples: torch.Tensor,
        *,
        max_iter: int = 100,
        tol: float = 1e-6,
        sample_weights: torch.Tensor | None = None,
    ) -> LloydMaxFitState:
        values = samples.reshape(-1).to(dtype=torch.float32).clamp(self.min_val, self.max_val)
        if values.numel() == 0:
            raise ValueError("samples must not be empty")

        if sample_weights is None:
            weights = torch.ones_like(values)
        else:
            weights = sample_weights.reshape(-1).to(dtype=torch.float32)
            if weights.shape != values.shape:
                raise ValueError("sample_weights must match the flattened sample shape")
            if torch.any(weights < 0) or not torch.any(weights > 0):
                raise ValueError("sample_weights must be non-negative with a positive sum")

        return self._fit_weighted(values, weights, max_iter=max_iter, tol=tol)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        if not torch.isfinite(x).all():
            raise ValueError("values must be finite")
        values = x.to(dtype=torch.float32).clamp(self.min_val, self.max_val)
        codes = torch.bucketize(values, self.boundaries[1:-1], right=False)
        return codes.to(dtype=torch.long)

    def decode(self, codes: torch.Tensor) -> torch.Tensor:
        if codes.is_floating_point() or codes.dtype == torch.bool:
            raise TypeError("codes must use an integer dtype")
        if codes.numel() and (torch.any(codes < 0) or torch.any(codes >= self.levels)):
            raise ValueError("codes contain a value outside the quantizer range")
        return self.centroids[codes.to(dtype=torch.long)]

    def reconstruction_levels(self) -> torch.Tensor:
        return self.centroids.clone()

    def decision_boundaries(self) -> torch.Tensor:
        return self.boundaries.clone()

    def to_dict(self) -> dict[str, object]:
        return {
            "type": "lloyd_max",
            "source": self.source,
            "bits": self.bits,
            "levels": self.levels,
            "min_val": float(self.min_val),
            "max_val": float(self.max_val),
            "iterations": None if self.fit_state is None else self.fit_state.iterations,
            "converged": None if self.fit_state is None else self.fit_state.converged,
            "reconstruction_levels": self.reconstruction_levels().tolist(),
            "decision_boundaries": self.decision_boundaries().tolist(),
        }

    def _fit_weighted(
        self,
        values: torch.Tensor,
        weights: torch.Tensor,
        *,
        max_iter: int,
        tol: float,
    ) -> LloydMaxFitState:
        values = values.to(dtype=torch.float32)
        weights = weights.to(dtype=torch.float32)

        centroids = self.centroids.clone()
        converged = False
        distortions: list[float] = []

        if max_iter <= 0:
            raise ValueError("max_iter must be positive")
        if tol < 0:
            raise ValueError("tol must be non-negative")

        for _iteration in range(1, max_iter + 1):
            boundaries = self._centroids_to_boundaries(centroids)
            assignments = torch.bucketize(values, boundaries[1:-1], right=False)

            weighted_sums = torch.zeros(self.levels, dtype=torch.float32)
            weight_sums = torch.zeros(self.levels, dtype=torch.float32)
            weighted_sums.scatter_add_(0, assignments, values * weights)
            weight_sums.scatter_add_(0, assignments, weights)

            new_centroids = centroids.clone()
            valid = weight_sums > 0
            new_centroids[valid] = weighted_sums[valid] / weight_sums[valid]

            distortion = torch.sum(weights * (values - new_centroids[assignments]) ** 2)
            distortions.append(float((distortion / torch.sum(weights)).item()))

            new_centroids = torch.sort(new_centroids).values
            max_delta = torch.max(torch.abs(new_centroids - centroids)).item()
            centroids = new_centroids

            if max_delta <= tol:
                converged = True
                break

        boundaries = self._centroids_to_boundaries(centroids)
        self.centroids = centroids
        self.boundaries = boundaries
        self.fit_state = LloydMaxFitState(
            centroids=centroids.clone(),
            boundaries=boundaries.clone(),
            iterations=_iteration,
            converged=converged,
            distortions=tuple(distortions),
        )
        return self.fit_state

    def _centroids_to_boundaries(self, centroids: torch.Tensor) -> torch.Tensor:
        boundaries = torch.empty(self.levels + 1, dtype=torch.float32)
        boundaries[0] = self.min_val
        boundaries[-1] = self.max_val
        if self.levels > 1:
            boundaries[1:-1] = 0.5 * (centroids[:-1] + centroids[1:])
        return boundaries
