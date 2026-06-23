from __future__ import annotations

from dataclasses import dataclass

import torch


@dataclass(slots=True)
class LloydMaxFitState:
    centroids: torch.Tensor
    boundaries: torch.Tensor
    iterations: int
    converged: bool


class LloydMaxQuantizer:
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
    ) -> "LloydMaxQuantizer":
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
    ) -> "LloydMaxQuantizer":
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

        if sample_weights is None:
            weights = torch.ones_like(values)
        else:
            weights = sample_weights.reshape(-1).to(dtype=torch.float32)

        return self._fit_weighted(values, weights, max_iter=max_iter, tol=tol)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        values = x.to(dtype=torch.float32).clamp(self.min_val, self.max_val)
        codes = torch.bucketize(values, self.boundaries[1:-1], right=False)
        return codes.to(dtype=torch.long)

    def decode(self, codes: torch.Tensor) -> torch.Tensor:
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

        for iteration in range(1, max_iter + 1):
            boundaries = self._centroids_to_boundaries(centroids)
            assignments = torch.bucketize(values, boundaries[1:-1], right=False)

            weighted_sums = torch.zeros(self.levels, dtype=torch.float32)
            weight_sums = torch.zeros(self.levels, dtype=torch.float32)
            weighted_sums.scatter_add_(0, assignments, values * weights)
            weight_sums.scatter_add_(0, assignments, weights)

            new_centroids = centroids.clone()
            valid = weight_sums > 0
            new_centroids[valid] = weighted_sums[valid] / weight_sums[valid]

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
            iterations=iteration,
            converged=converged,
        )
        return self.fit_state

    def _centroids_to_boundaries(self, centroids: torch.Tensor) -> torch.Tensor:
        boundaries = torch.empty(self.levels + 1, dtype=torch.float32)
        boundaries[0] = self.min_val
        boundaries[-1] = self.max_val
        if self.levels > 1:
            boundaries[1:-1] = 0.5 * (centroids[:-1] + centroids[1:])
        return boundaries
