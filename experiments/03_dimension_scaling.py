from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any, TypedDict

import torch
from scipy.stats import kurtosis, skew

from common.cli import create_experiment_parser, positive_int
from common.io import save_experiment_results
from common.metrics import (
    cosine_similarity,
    mse,
    relative_l2_error,
)
from common.plotting import create_dimension_scaling_figures
from common.statistics import compute_distribution_stats
from turboquant_minimal.codec import MinTurboQuant

DIMENSIONS = [128, 256, 512, 768, 1024, 1536, 3072]
N_BITS = 4


class DimensionResult(TypedDict):
    cosine_sim: float
    mse: float
    relative_l2_error: float
    unique_codes: int
    code_utilization: float
    rotated_mean: float
    rotated_std: float
    theoretical_std: float
    std_error: float
    skewness: float
    kurtosis: float
    seed: int
    dims: int
    n_bits: int


def _generate_dataset(n_vectors: int, dims: int, seed: int = 42) -> list[torch.Tensor]:
    generator = torch.Generator().manual_seed(seed)
    dataset: list[torch.Tensor] = []
    for _ in range(n_vectors):
        x = torch.randn(dims, generator=generator)
        x = x / torch.norm(x)
        dataset.append(x)
    return dataset


def _evaluate_dimension(
    dataset: Sequence[torch.Tensor], dims: int, n_bits: int
) -> list[DimensionResult]:
    results: list[DimensionResult] = []

    codec = MinTurboQuant(dim=dims, n_bits=n_bits, seed=42, show_stats=False)

    theoretical_std = 1.0 / math.sqrt(dims)
    levels = 2**n_bits

    for x in dataset:
        codes = codec.encode(x)
        rotated = codec.last_rotated
        if rotated is None:
            raise RuntimeError("codec did not retain rotated coordinates")
        x_hat = codec.decode(codes)
        x_hat = x_hat / torch.norm(x_hat)

        rotated_np = rotated.numpy()

        unique_codes = torch.unique(codes).shape[0]

        results.append(
            {
                "cosine_sim": cosine_similarity(x, x_hat),
                "mse": mse(x, x_hat),
                "relative_l2_error": relative_l2_error(x, x_hat),
                "unique_codes": unique_codes,
                "code_utilization": unique_codes / levels,
                "rotated_mean": float(rotated_np.mean()),
                "rotated_std": float(rotated_np.std()),
                "theoretical_std": theoretical_std,
                "std_error": abs(float(rotated_np.std()) - theoretical_std),
                "skewness": float(skew(rotated_np)),
                "kurtosis": float(kurtosis(rotated_np, fisher=True)),
                "seed": 42,
                "dims": dims,
                "n_bits": n_bits,
            }
        )

    return results


def summarize_dimension_results(
    results_by_dim: dict[int, list[DimensionResult]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {}

    for dim, results in results_by_dim.items():
        summary[str(dim)] = {
            "cosine_sim": compute_distribution_stats([r["cosine_sim"] for r in results]),
            "mse": compute_distribution_stats([r["mse"] for r in results]),
            "relative_l2_error": compute_distribution_stats(
                [r["relative_l2_error"] for r in results]
            ),
            "code_utilization": compute_distribution_stats(
                [r["code_utilization"] for r in results]
            ),
            "rotated_mean": compute_distribution_stats([r["rotated_mean"] for r in results]),
            "rotated_std": compute_distribution_stats([r["rotated_std"] for r in results]),
            "std_error": compute_distribution_stats([r["std_error"] for r in results]),
            "skewness": compute_distribution_stats([r["skewness"] for r in results]),
            "kurtosis": compute_distribution_stats([r["kurtosis"] for r in results]),
            "n_experiments": len(results),
        }

    return summary


def run_experiment(
    dims: Sequence[int] = DIMENSIONS,
    n_experiments: int = 1000,
    n_bits: int = N_BITS,
    output_dir: str | Path = "results",
) -> tuple[dict[str, Any], dict[int, list[DimensionResult]], Path]:
    print("-" * 70)
    print("Experimental Framework: Dimension Scaling")
    print("-" * 70)
    print(f"Dimensions: {dims}")
    print(f"Experiments per dimension: {n_experiments}")
    print(f"Bitwidth: {n_bits}")
    print(f"Total experiments: {len(dims) * n_experiments}")
    print("-" * 70)

    results_by_dim: dict[int, list[DimensionResult]] = {}

    for dim in dims:
        print(f"\nEvaluating d={dim}...")

        dataset = _generate_dataset(n_vectors=n_experiments, dims=dim, seed=42)

        results_by_dim[dim] = _evaluate_dimension(
            dataset=dataset,
            dims=dim,
            n_bits=n_bits,
        )

        results = results_by_dim[dim]
        cs_mean = sum(r["cosine_sim"] for r in results) / len(results)
        std_mean = sum(r["rotated_std"] for r in results) / len(results)
        theoretical = 1.0 / math.sqrt(dim)
        print(
            f"  cosine={cs_mean:.4f}, empirical_std={std_mean:.6f}, "
            f"theoretical_std={theoretical:.6f}"
        )

    summary = summarize_dimension_results(results_by_dim)

    summary["timestamp"] = datetime.now().isoformat()
    summary["dimensions"] = dims
    summary["n_experiments"] = n_experiments
    summary["n_bits"] = n_bits
    summary["uniform_assignment"] = "nearest_reconstruction_level"

    output_path = Path(output_dir) / "turboquant_inspired" / "phase_03_dimension_scaling_nearest"

    results_file, stats_file = save_experiment_results(
        output_path,
        results_by_dim,
        summary,
    )

    print(f"\nResults saved to: {output_path}")
    print(f"{results_file.name}")
    print(f"{stats_file.name}")

    create_dimension_scaling_figures(results_by_dim, summary, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    return summary, results_by_dim, output_path


if __name__ == "__main__":
    parser = create_experiment_parser("Dimension Scaling Experiment")
    parser.add_argument("--dims", type=positive_int, nargs="+", default=DIMENSIONS)
    parser.add_argument(
        "--n", type=positive_int, default=1000, help="Number of experiments per dimension"
    )
    parser.add_argument("--bits", type=positive_int, default=N_BITS, help="Quantization bits")
    args = parser.parse_args()

    run_experiment(
        dims=args.dims,
        n_experiments=args.n,
        n_bits=args.bits,
        output_dir=args.output_dir,
    )
