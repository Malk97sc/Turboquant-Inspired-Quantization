from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import torch

from common.cli import create_experiment_parser, positive_int
from common.io import save_experiment_results
from common.metrics import cosine_similarity, mse, relative_l2_error
from common.plotting import create_rotation_ablation_figures
from common.statistics import compute_distribution_stats
from turboquant_minimal.quantizer import UniformQuantizer
from turboquant_minimal.rotation import RandomRotation

DIMENSIONS = [128, 256, 512, 768, 1024, 1536]
BITWIDTHS = [2, 3, 4, 5, 6, 8]
METHODS = ["no_rotation", "random_rotation"]


def _generate_gaussian_dataset(n_vectors: int, dims: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    vectors = torch.randn(n_vectors, dims, generator=generator)
    normalized: torch.Tensor = vectors / torch.linalg.vector_norm(vectors, dim=1, keepdim=True)
    return normalized


def _generate_sparse_dataset(n_vectors: int, dims: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    active = max(4, int(round(math.sqrt(dims))))
    vectors = torch.zeros(n_vectors, dims)

    for row in range(n_vectors):
        indices = torch.randperm(dims, generator=generator)[:active]
        values = torch.randn(active, generator=generator)
        vectors[row, indices] = values

    normalized: torch.Tensor = vectors / torch.linalg.vector_norm(vectors, dim=1, keepdim=True)
    return normalized


def _generate_dataset(n_vectors: int, dims: int, seed: int, data_model: str) -> torch.Tensor:
    if data_model == "gaussian":
        return _generate_gaussian_dataset(n_vectors=n_vectors, dims=dims, seed=seed)

    if data_model == "sparse":
        return _generate_sparse_dataset(n_vectors=n_vectors, dims=dims, seed=seed)

    raise ValueError(f"Unsupported data model: {data_model}")


def _build_quantizer(dims: int, bits: int) -> UniformQuantizer:
    sigma = 1.0 / math.sqrt(dims)
    return UniformQuantizer(bits=bits, min_val=-4.0 * sigma, max_val=4.0 * sigma)


def _evaluate_reconstruction(
    originals: torch.Tensor,
    reconstructions: torch.Tensor,
    codes: torch.Tensor,
    bits: int,
) -> list[dict[str, float]]:
    levels = 2**bits
    results = []

    for vector, reconstruction, code_row in zip(originals, reconstructions, codes, strict=True):
        unique_codes = torch.unique(code_row).shape[0]
        results.append(
            {
                "cosine_sim": cosine_similarity(vector, reconstruction),
                "mse": mse(vector, reconstruction),
                "relative_l2_error": relative_l2_error(vector, reconstruction),
                "unique_codes": int(unique_codes),
                "code_utilization": float(unique_codes / levels),
                "compression_ratio": float(32 / bits),
            }
        )

    return results


def _evaluate_no_rotation(dataset: torch.Tensor, dims: int, bits: int) -> list[dict[str, float]]:
    quantizer = _build_quantizer(dims=dims, bits=bits)
    codes = quantizer.encode(dataset)
    reconstructions = quantizer.decode(codes)
    return _evaluate_reconstruction(dataset, reconstructions, codes, bits)


def _evaluate_random_rotation(
    dataset: torch.Tensor,
    rotated_dataset: torch.Tensor,
    rotation: RandomRotation,
    dims: int,
    bits: int,
) -> list[dict[str, float]]:
    quantizer = _build_quantizer(dims=dims, bits=bits)
    codes = quantizer.encode(rotated_dataset)
    reconstructed_rotated = quantizer.decode(codes)
    reconstructions = rotation.inverse(reconstructed_rotated)
    return _evaluate_reconstruction(dataset, reconstructions, codes, bits)


def _summarize_bitwidth_results(
    results_by_bits: dict[int, list[dict[str, float]]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {}

    for bits, results in results_by_bits.items():
        summary[str(bits)] = {
            "cosine_sim": compute_distribution_stats([r["cosine_sim"] for r in results]),
            "mse": compute_distribution_stats([r["mse"] for r in results]),
            "relative_l2_error": compute_distribution_stats(
                [r["relative_l2_error"] for r in results]
            ),
            "code_utilization": compute_distribution_stats(
                [r["code_utilization"] for r in results]
            ),
            "compression_ratio": float(np.mean([r["compression_ratio"] for r in results])),
            "n_experiments": len(results),
        }

    return summary


def _summarize_method_results(
    results_by_dim: dict[int, dict[int, list[dict[str, float]]]],
) -> dict[str, Any]:
    return {
        str(dim): _summarize_bitwidth_results(results_by_bits)
        for dim, results_by_bits in results_by_dim.items()
    }


def _compute_improvements(
    methods_stats: dict[str, Any], dimensions: Sequence[int], bitwidths: Sequence[int]
) -> dict[str, Any]:
    improvements: dict[str, Any] = {}

    for dim in dimensions:
        dim_improvements = {}
        for bits in bitwidths:
            no_rotation = methods_stats["no_rotation"][str(dim)][str(bits)]
            rotation = methods_stats["random_rotation"][str(dim)][str(bits)]
            dim_improvements[str(bits)] = {
                "mse_reduction_factor": float(no_rotation["mse"]["mean"] / rotation["mse"]["mean"]),
                "cosine_gain": float(
                    rotation["cosine_sim"]["mean"] - no_rotation["cosine_sim"]["mean"]
                ),
                "relative_l2_reduction": float(
                    no_rotation["relative_l2_error"]["mean"] - rotation["relative_l2_error"]["mean"]
                ),
            }
        improvements[str(dim)] = dim_improvements

    return improvements


def _print_summary(stats: dict[str, Any]) -> None:
    print(f"\n{'-' * 70}")
    print("STATISTICAL SUMMARY")
    print(f"{'-' * 70}")

    for dim in stats["dimensions"]:
        print(f"\nd={dim}")
        for bits in stats["bitwidths"]:
            no_rotation = stats["methods_stats"]["no_rotation"][str(dim)][str(bits)]
            rotation = stats["methods_stats"]["random_rotation"][str(dim)][str(bits)]
            improvement = stats["improvements"][str(dim)][str(bits)]
            print(
                f"  {bits} bits | "
                f"mse no-rot={no_rotation['mse']['mean']:.2e}, "
                f"rot={rotation['mse']['mean']:.2e}, "
                f"gain={improvement['mse_reduction_factor']:.2f}x | "
                f"cos no-rot={no_rotation['cosine_sim']['mean']:.4f}, "
                f"rot={rotation['cosine_sim']['mean']:.4f}"
            )


def run_experiment(
    dims: Sequence[int] = DIMENSIONS,
    bitwidths: Sequence[int] = BITWIDTHS,
    n_vectors: int = 1000,
    data_model: str = "sparse",
    output_dir: str | Path = "results",
) -> tuple[
    dict[str, Any],
    dict[str, dict[int, dict[int, list[dict[str, float]]]]],
    Path,
]:
    print("-" * 70)
    print("Experimental Framework: Rotation Ablation")
    print("-" * 70)
    print(f"Dimensions: {dims}")
    print(f"Bitwidths: {bitwidths}")
    print(f"Vectors per dimension: {n_vectors}")
    print(f"Data model: {data_model}")
    print("-" * 70)

    results_by_method: dict[str, dict[int, dict[int, list[dict[str, float]]]]] = {
        method: {} for method in METHODS
    }

    for dim in dims:
        print(f"\nEvaluating d={dim}...")
        dataset = _generate_dataset(n_vectors=n_vectors, dims=dim, seed=42, data_model=data_model)
        rotation = RandomRotation(dim=dim, seed=42)
        rotated_dataset = rotation.apply(dataset)

        for method in METHODS:
            results_by_method[method][dim] = {}

        for bits in bitwidths:
            results_by_method["no_rotation"][dim][bits] = _evaluate_no_rotation(
                dataset=dataset,
                dims=dim,
                bits=bits,
            )
            results_by_method["random_rotation"][dim][bits] = _evaluate_random_rotation(
                dataset=dataset,
                rotated_dataset=rotated_dataset,
                rotation=rotation,
                dims=dim,
                bits=bits,
            )

    methods_stats = {
        method: _summarize_method_results(results_by_method[method]) for method in METHODS
    }
    improvements = _compute_improvements(methods_stats, dims, bitwidths)

    stats: dict[str, Any] = {
        "timestamp": datetime.now().isoformat(),
        "dimensions": dims,
        "bitwidths": bitwidths,
        "n_vectors": n_vectors,
        "data_model": data_model,
        "methods": METHODS,
        "methods_stats": methods_stats,
        "improvements": improvements,
        "reference_dimension": dims[-1],
        "uniform_assignment": "nearest_reconstruction_level",
    }

    output_path = Path(output_dir) / "turboquant_inspired" / "phase_05_rotation_ablation_nearest"
    results_file, stats_file = save_experiment_results(output_path, results_by_method, stats)

    print(f"\nResults saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")

    create_rotation_ablation_figures(results_by_method, stats, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    _print_summary(stats)

    return stats, results_by_method, output_path


if __name__ == "__main__":
    parser = create_experiment_parser("Rotation Ablation")
    parser.add_argument("--dims", type=positive_int, nargs="+", default=DIMENSIONS)
    parser.add_argument("--bits", type=positive_int, nargs="+", default=BITWIDTHS)
    parser.add_argument(
        "--n", type=positive_int, default=1000, help="Number of vectors per dimension"
    )
    parser.add_argument(
        "--data-model",
        choices=["sparse", "gaussian"],
        default="sparse",
        help="Source distribution for normalized input vectors",
    )

    args = parser.parse_args()

    run_experiment(
        dims=args.dims,
        bitwidths=args.bits,
        n_vectors=args.n,
        data_model=args.data_model,
        output_dir=args.output_dir,
    )
