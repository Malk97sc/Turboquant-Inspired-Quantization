from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import torch
from numpy.typing import NDArray
from scipy.stats import kstest, kurtosis, normaltest, skew

from common.cli import create_experiment_parser, positive_int
from common.io import save_experiment_results
from common.plotting import create_gaussianity_analysis_figures
from turboquant_minimal.rotation import RandomRotation

DIMENSIONS = [128, 256, 512, 768, 1024, 1536, 3072]


def _generate_normalized_vectors(n_vectors: int, dims: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    vectors = torch.randn(n_vectors, dims, generator=generator)
    normalized: torch.Tensor = vectors / torch.linalg.vector_norm(vectors, dim=1, keepdim=True)
    return normalized


def _rotated_coordinates(n_vectors: int, dims: int, seed: int) -> NDArray[np.float32]:
    vectors = _generate_normalized_vectors(n_vectors=n_vectors, dims=dims, seed=seed)
    rotation = RandomRotation(dim=dims, seed=seed)
    rotated = rotation.apply(vectors)
    return rotated.flatten().detach().cpu().numpy()


def _analyze_distribution(
    samples: NDArray[np.float32], dims: int
) -> dict[str, float | int | dict[str, float]]:
    theoretical_std = 1.0 / math.sqrt(dims)
    normal_statistic, normal_pvalue = normaltest(samples)
    ks_statistic, ks_pvalue = kstest(samples, "norm", args=(0.0, theoretical_std))

    return {
        "mean": float(np.mean(samples)),
        "std": float(np.std(samples)),
        "theoretical_std": theoretical_std,
        "std_error": float(abs(np.std(samples) - theoretical_std)),
        "skewness": float(skew(samples)),
        "excess_kurtosis": float(kurtosis(samples, fisher=True)),
        "normaltest": {
            "statistic": float(normal_statistic),
            "pvalue": float(normal_pvalue),
        },
        "kstest": {
            "statistic": float(ks_statistic),
            "pvalue": float(ks_pvalue),
        },
        "n_coordinates": int(samples.size),
    }


def _print_summary(stats: dict[str, Any]) -> None:
    print(f"\n{'-' * 70}")
    print("STATISTICAL SUMMARY")
    print(f"{'-' * 70}")

    for dim in stats["dimensions"]:
        dim_stats = stats["dimension_stats"][str(dim)]
        print(
            f"d={dim:4d} | mean={dim_stats['mean']:+.3e} | "
            f"std={dim_stats['std']:.6f} | target={dim_stats['theoretical_std']:.6f} | "
            f"skew={dim_stats['skewness']:+.4f} | "
            f"kurt={dim_stats['excess_kurtosis']:+.4f} | "
            f"KS={dim_stats['kstest']['statistic']:.4f}"
        )


def run_experiment(
    dims: Sequence[int] = DIMENSIONS,
    n_vectors: int = 1000,
    output_dir: str | Path = "results",
) -> tuple[dict[str, Any], dict[str, dict[str, float | int | dict[str, float]]], Path]:
    print("-" * 70)
    print("Experimental Framework: Gaussianity Analysis")
    print("-" * 70)
    print(f"Dimensions: {dims}")
    print(f"Vectors per dimension: {n_vectors}")
    print("-" * 70)

    samples_by_dim: dict[int, NDArray[np.float32]] = {}
    dimension_stats: dict[str, dict[str, float | int | dict[str, float]]] = {}

    for dim in dims:
        print(f"\nAnalyzing d={dim}...")
        samples = _rotated_coordinates(n_vectors=n_vectors, dims=dim, seed=42)
        samples_by_dim[dim] = samples
        dimension_stats[str(dim)] = _analyze_distribution(samples, dims=dim)

    stats: dict[str, Any] = {
        "timestamp": datetime.now().isoformat(),
        "dimensions": dims,
        "n_vectors": n_vectors,
        "dimension_stats": dimension_stats,
    }

    output_path = Path(output_dir) / "turboquant_inspired" / "phase_05_gaussianity_analysis"
    detailed_results = {str(dim): dimension_stats[str(dim)] for dim in dims}

    results_file, stats_file = save_experiment_results(output_path, detailed_results, stats)

    print(f"\nResults saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")

    create_gaussianity_analysis_figures(samples_by_dim, stats, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    _print_summary(stats)

    return stats, detailed_results, output_path


if __name__ == "__main__":
    parser = create_experiment_parser("Gaussianity Analysis")
    parser.add_argument("--dims", type=positive_int, nargs="+", default=DIMENSIONS)
    parser.add_argument(
        "--n", type=positive_int, default=1000, help="Number of vectors per dimension"
    )

    args = parser.parse_args()

    run_experiment(
        dims=args.dims,
        n_vectors=args.n,
        output_dir=args.output_dir,
    )
