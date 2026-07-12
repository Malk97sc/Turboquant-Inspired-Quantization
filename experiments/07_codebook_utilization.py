from __future__ import annotations

import argparse
import math
from datetime import datetime
from pathlib import Path

import torch

from common.io import save_experiment_results
from common.plotting import create_codebook_utilization_figures
from common.statistics import (
    compute_distribution_stats,
    compute_integer_stats,
    summarize_code_distribution,
)
from turboquant_minimal.codec import MinTurboQuant
from turboquant_minimal.quantizer import UniformQuantizer

BITWIDTHS = [2, 3, 4, 5, 6, 8]
DATA_MODELS = ["gaussian", "sparse"]
METHODS = ["no_rotation", "random_rotation"]
REFERENCE_DIMENSION = 1536
ROTATION_SEED = 42


def _generate_gaussian_dataset(n_vectors: int, dims: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    vectors = torch.randn(n_vectors, dims, generator=generator)
    return vectors / torch.linalg.vector_norm(vectors, dim=1, keepdim=True)


def _generate_sparse_dataset(n_vectors: int, dims: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    active = max(4, int(round(math.sqrt(dims))))
    vectors = torch.zeros(n_vectors, dims)

    for row in range(n_vectors):
        indices = torch.randperm(dims, generator=generator)[:active]
        values = torch.randn(active, generator=generator)
        vectors[row, indices] = values

    return vectors / torch.linalg.vector_norm(vectors, dim=1, keepdim=True)


def _generate_dataset(n_vectors: int, dims: int, seed: int, data_model: str) -> torch.Tensor:
    if data_model == "gaussian":
        return _generate_gaussian_dataset(n_vectors=n_vectors, dims=dims, seed=seed)

    if data_model == "sparse":
        return _generate_sparse_dataset(n_vectors=n_vectors, dims=dims, seed=seed)

    raise ValueError(f"Unsupported data model: {data_model}")


def _build_quantizer(bits: int, dims: int) -> UniformQuantizer:
    sigma = 1.0 / math.sqrt(dims)
    return UniformQuantizer(bits=bits, min_val=-4.0 * sigma, max_val=4.0 * sigma)


def _encode_codes(method: str, dataset: torch.Tensor, dims: int, bits: int) -> torch.Tensor:
    if method == "no_rotation":
        quantizer = _build_quantizer(bits=bits, dims=dims)
        return quantizer.encode(dataset)

    if method == "random_rotation":
        codec = MinTurboQuant(dim=dims, n_bits=bits, seed=ROTATION_SEED, show_stats=False)
        return torch.stack([codec.encode(vector) for vector in dataset], dim=0)

    raise ValueError(f"Unsupported method: {method}")


def _code_statistics(codes: torch.Tensor, bits: int) -> dict[str, object]:
    levels = 1 << bits
    flat_codes = codes.reshape(-1).to(dtype=torch.int64)
    counts = torch.bincount(flat_codes, minlength=levels).cpu().numpy()

    per_vector_unique = [int(torch.unique(row).shape[0]) for row in codes]
    per_vector_utilization = [unique / levels for unique in per_vector_unique]

    return {
        **summarize_code_distribution(counts, levels),
        "vector_unique_codes": compute_integer_stats(per_vector_unique),
        "vector_code_utilization": compute_distribution_stats(per_vector_utilization),
    }


def _summarize_results(results_by_bit: dict[int, list[dict[str, object]]]) -> dict[str, object]:
    summary = {}

    for bits, results in results_by_bit.items():
        run = results[0]
        summary[str(bits)] = {
            "vector_unique_codes": run["vector_unique_codes"],
            "vector_code_utilization": run["vector_code_utilization"],
            "occupied_codes": compute_integer_stats([run["occupied_codes"]]),
            "entropy_bits": compute_distribution_stats([run["entropy_bits"]]),
            "effective_codes": compute_distribution_stats([run["effective_codes"]]),
            "effective_code_utilization": compute_distribution_stats(
                [run["effective_code_utilization"]]
            ),
            "code_occupancy": compute_distribution_stats([run["code_occupancy"]]),
            "quantization_efficiency": compute_distribution_stats(
                [run["quantization_efficiency"]]
            ),
            "compression_ratio": float(run["compression_ratio"]),
            "n_experiments": len(results),
        }

    return summary


def _print_summary(stats: dict[str, object]) -> None:
    print(f"\n{'-' * 70}")
    print("STATISTICAL SUMMARY")
    print(f"{'-' * 70}")

    for data_model in stats["data_models"]:
        print(f"\nData model: {data_model}")
        for method in stats["methods"]:
            print(f"  Method: {method.replace('_', ' ')}")
            for bits in stats["bitwidths"]:
                bit_stats = stats["results_stats"][data_model][method][str(bits)]
                print(
                    f"    {bits} bits | "
                    f"H={bit_stats['entropy_bits']['mean']:.3f} bits | "
                    f"u={bit_stats['vector_code_utilization']['mean']:.3f} | "
                    f"eff={bit_stats['quantization_efficiency']['mean']:.3f}"
                )


def _write_conclusion(stats: dict[str, object], output_path: Path) -> None:
    sparse_no_rotation = stats["results_stats"]["sparse"]["no_rotation"]["4"]
    sparse_rotation = stats["results_stats"]["sparse"]["random_rotation"]["4"]
    gaussian_no_rotation = stats["results_stats"]["gaussian"]["no_rotation"]["4"]
    gaussian_rotation = stats["results_stats"]["gaussian"]["random_rotation"]["4"]

    lines = [
        "# Phase 5: Codebook Utilization Study",
        "",
        "## Conclusion",
        "",
        (
            "The codebook utilization study measures how much of the scalar "
            "quantizer is actually used under different source models and with "
            "or without random rotation."
        ),
        "",
        (
            "At the reference dimension of 1536, the Gaussian source is "
            "already close to the entropy limit of the quantizer, so rotation "
            "changes the code distribution only marginally. The sparse source "
            "behaves differently: without rotation, the code distribution is "
            "more concentrated, while rotation spreads mass across the "
            "codebook and raises entropy, occupancy, and effective utilization."
        ),
        "",
        "### 4-Bit Summary",
        "",
        (
            "| Source | Method | Entropy (bits) | Mean Unique Codes | "
            "Mean Utilization | Quantization Efficiency |"
        ),
        "| --- | --- | ---: | ---: | ---: | ---: |",
        (
            f"| Gaussian | No rotation | "
            f"{gaussian_no_rotation['entropy_bits']['mean']:.3f} | "
            f"{gaussian_no_rotation['vector_unique_codes']['mean']:.2f} | "
            f"{gaussian_no_rotation['vector_code_utilization']['mean']:.3f} | "
            f"{gaussian_no_rotation['quantization_efficiency']['mean']:.3f} |"
        ),
        (
            f"| Gaussian | Rotation | "
            f"{gaussian_rotation['entropy_bits']['mean']:.3f} | "
            f"{gaussian_rotation['vector_unique_codes']['mean']:.2f} | "
            f"{gaussian_rotation['vector_code_utilization']['mean']:.3f} | "
            f"{gaussian_rotation['quantization_efficiency']['mean']:.3f} |"
        ),
        (
            f"| Sparse | No rotation | "
            f"{sparse_no_rotation['entropy_bits']['mean']:.3f} | "
            f"{sparse_no_rotation['vector_unique_codes']['mean']:.2f} | "
            f"{sparse_no_rotation['vector_code_utilization']['mean']:.3f} | "
            f"{sparse_no_rotation['quantization_efficiency']['mean']:.3f} |"
        ),
        (
            f"| Sparse | Rotation | "
            f"{sparse_rotation['entropy_bits']['mean']:.3f} | "
            f"{sparse_rotation['vector_unique_codes']['mean']:.2f} | "
            f"{sparse_rotation['vector_code_utilization']['mean']:.3f} | "
            f"{sparse_rotation['quantization_efficiency']['mean']:.3f} |"
        ),
        "",
        (
            "The main takeaway is that entropy and effective utilization are "
            "source dependent. Gaussian inputs already match the uniform "
            "scalar quantizer fairly well, while structured sparse inputs "
            "benefit from rotation because it makes the code distribution more "
            "balanced."
        ),
        "",
        (
            f"*Generated on {datetime.now().isoformat()}. Reproducible via "
            "`uv run experiments/07_codebook_utilization.py`.*"
        ),
        "",
    ]

    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    dims: int = REFERENCE_DIMENSION,
    n_vectors: int = 1000,
    output_dir: str = "results",
):
    print("-" * 70)
    print("Experimental Framework: Codebook Utilization Study")
    print("-" * 70)
    print(f"Dimension: {dims}")
    print(f"Vectors per condition: {n_vectors}")
    print(f"Bitwidths: {BITWIDTHS}")
    print(f"Data models: {DATA_MODELS}")
    print(f"Methods: {METHODS}")
    print("-" * 70)

    results_by_model: dict[str, dict[str, dict[int, list[dict[str, object]]]]] = {
        model: {method: {} for method in METHODS} for model in DATA_MODELS
    }

    for data_model in DATA_MODELS:
        print(f"\nEvaluating data model: {data_model}")
        dataset = _generate_dataset(n_vectors=n_vectors, dims=dims, seed=42, data_model=data_model)

        for method in METHODS:
            for bits in BITWIDTHS:
                codes = _encode_codes(method, dataset, dims=dims, bits=bits)
                code_stats = _code_statistics(codes, bits)
                code_stats["compression_ratio"] = float(32 / bits)
                results_by_model[data_model][method][bits] = [code_stats]

    results_stats = {
        data_model: {
            method: _summarize_results(results_by_model[data_model][method])
            for method in METHODS
        }
        for data_model in DATA_MODELS
    }

    stats = {
        "dimensions": [dims],
        "reference_dimension": dims,
        "bitwidths": BITWIDTHS,
        "data_models": DATA_MODELS,
        "methods": METHODS,
        "n_vectors": n_vectors,
        "rotation_seed": ROTATION_SEED,
        "results_stats": results_stats,
        "timestamp": datetime.now().isoformat(),
    }

    output_path = Path(output_dir) / "turboquant_minimal" / "phase_05_codebook_utilization"
    results_file, stats_file = save_experiment_results(output_path, results_by_model, stats)

    print(f"\nResults saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")

    create_codebook_utilization_figures(stats, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    _print_summary(stats)
    _write_conclusion(stats, output_path)

    return stats, results_by_model, output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Codebook Utilization Study")
    parser.add_argument("--dims", type=int, default=REFERENCE_DIMENSION)
    parser.add_argument("--n", type=int, default=1000, help="Number of vectors per condition")

    args = parser.parse_args()

    run_experiment(dims=args.dims, n_vectors=args.n)
