from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any, TypedDict

import numpy as np
import torch

from common.cli import create_experiment_parser, positive_int
from common.io import save_experiment_results
from common.metrics import (
    cosine_similarity,
    mse,
    relative_l2_error,
)
from common.plotting import create_bitwidth_study_figures
from common.statistics import compute_distribution_stats
from turboquant_minimal.codec import MinTurboQuant

BITWIDTHS = [2, 3, 4, 5, 6, 8]


class BitwidthResult(TypedDict):
    cosine_sim: float
    mse: float
    relative_l2_error: float
    unique_codes: int
    code_utilization: float
    compression_ratio: float


def _generate_dataset(n_vectors: int, dims: int, seed: int = 42) -> list[torch.Tensor]:
    generator = torch.Generator().manual_seed(seed)

    dataset: list[torch.Tensor] = []

    for _ in range(n_vectors):
        x = torch.randn(dims, generator=generator)
        x = x / torch.norm(x)
        dataset.append(x)

    return dataset


def _evaluate_bitwidth(
    dataset: Sequence[torch.Tensor], dims: int, n_bits: int
) -> list[BitwidthResult]:
    results: list[BitwidthResult] = []

    codec = MinTurboQuant(
        dim=dims,
        n_bits=n_bits,
        seed=42,
        show_stats=False,
    )

    levels = 2**n_bits

    for x in dataset:
        codes = codec.encode(x)
        x_hat = codec.decode(codes)

        x_hat = x_hat / torch.norm(x_hat)

        unique_codes = torch.unique(codes).shape[0]

        results.append(
            {
                "cosine_sim": cosine_similarity(x, x_hat),
                "mse": mse(x, x_hat),
                "relative_l2_error": relative_l2_error(x, x_hat),
                "unique_codes": unique_codes,
                "code_utilization": unique_codes / levels,
                "compression_ratio": 32 / n_bits,
            }
        )

    return results


def summarize_bitwidth_results(
    results_by_bits: dict[int, list[BitwidthResult]],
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


def run_experiment(
    dims: int = 1536,
    n_vectors: int = 1000,
    output_dir: str | Path = "results",
) -> tuple[dict[str, Any], dict[int, list[BitwidthResult]], Path]:
    print("-" * 70)
    print("Experimental Framework: Bitwidth Study")
    print("-" * 70)
    print(f"Dimensions: {dims}")
    print(f"Vectors: {n_vectors}")
    print(f"Bitwidths: {BITWIDTHS}")
    print("-" * 70)

    dataset = _generate_dataset(n_vectors=n_vectors, dims=dims, seed=42)

    results_by_bits: dict[int, list[BitwidthResult]] = {}

    for bits in BITWIDTHS:
        print(f"\nEvaluating {bits}-bit quantization...")

        results_by_bits[bits] = _evaluate_bitwidth(
            dataset=dataset,
            dims=dims,
            n_bits=bits,
        )

    summary = summarize_bitwidth_results(results_by_bits)

    summary["timestamp"] = datetime.now().isoformat()
    summary["dims"] = dims
    summary["n_vectors"] = n_vectors
    summary["bitwidths"] = BITWIDTHS
    summary["uniform_assignment"] = "nearest_reconstruction_level"

    output_path = Path(output_dir) / "turboquant_inspired" / "phase_02_bitwidth_study_nearest"

    results_file, stats_file = save_experiment_results(
        output_path,
        results_by_bits,
        summary,
    )

    print(f"\nResults saved to: {output_path}")
    print(f"{results_file.name}")
    print(f"{stats_file.name}")
    create_bitwidth_study_figures(results_by_bits, summary, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    return summary, results_by_bits, output_path


if __name__ == "__main__":
    parser = create_experiment_parser("Bitwidth Study")

    parser.add_argument(
        "--dims",
        type=positive_int,
        default=1536,
    )

    parser.add_argument(
        "--n",
        type=positive_int,
        default=1000,
        help="Number of vectors",
    )

    args = parser.parse_args()

    run_experiment(
        dims=args.dims,
        n_vectors=args.n,
        output_dir=args.output_dir,
    )
