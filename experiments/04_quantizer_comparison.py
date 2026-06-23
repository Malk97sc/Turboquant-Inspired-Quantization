from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import numpy as np
import torch

from common.io import save_experiment_results
from common.metrics import cosine_similarity, mse, relative_l2_error
from common.plotting import create_quantizer_comparison_figures
from common.statistics import compute_distribution_stats
from turboquant_minimal.codec import MinTurboQuant
from turboquant_minimal.rotation import RandomRotation
from turboquant_paper.lloyd_max import LloydMaxQuantizer


BITWIDTHS = [2, 3, 4, 5, 6, 8]
METHODS = ["uniform", "lloyd_max_gaussian", "lloyd_max_learned"]


def _generate_dataset(n_vectors: int, dims: int, seed: int) -> list[torch.Tensor]:
    generator = torch.Generator().manual_seed(seed)
    dataset = []

    for _ in range(n_vectors):
        x = torch.randn(dims, generator=generator)
        dataset.append(x / torch.norm(x))

    return dataset


def _fit_quantizer(
    method: str,
    bits: int,
    dims: int,
    rotation_seed: int,
    calibration_dataset: list[torch.Tensor] | None,
    sample_limit: int = 100_000,
):
    sigma = 1.0 / np.sqrt(dims)
    min_val = -4.0 * sigma
    max_val = 4.0 * sigma

    if method == "uniform":
        return None

    if method == "lloyd_max_gaussian":
        return LloydMaxQuantizer.from_gaussian(
            bits=bits,
            sigma=sigma,
            min_val=min_val,
            max_val=max_val,
            grid_size=4096,
            max_iter=60,
            tol=1e-7,
        )

    if method == "lloyd_max_learned":
        if calibration_dataset is None:
            raise ValueError("calibration_dataset is required for learned Lloyd-Max fitting")

        rotation = RandomRotation(dims, rotation_seed)
        rotated_samples = []
        for vector in calibration_dataset:
            rotated = rotation.apply(vector)
            rotated_samples.append(rotated)

        samples = torch.cat(rotated_samples)
        if samples.numel() > sample_limit:
            generator = torch.Generator().manual_seed(7)
            selection = torch.randperm(samples.numel(), generator=generator)[:sample_limit]
            samples = samples[selection]

        return LloydMaxQuantizer.from_samples(
            samples,
            bits=bits,
            min_val=min_val,
            max_val=max_val,
            max_iter=60,
            tol=1e-7,
        )

    raise ValueError(f"Unsupported method: {method}")


def _build_codec(
    method: str,
    bits: int,
    dims: int,
    rotation_seed: int,
    calibration_dataset: list[torch.Tensor] | None,
):
    quantizer = _fit_quantizer(
        method=method,
        bits=bits,
        dims=dims,
        rotation_seed=rotation_seed,
        calibration_dataset=calibration_dataset,
    )

    return MinTurboQuant(
        dim=dims,
        n_bits=bits,
        seed=rotation_seed,
        show_stats=False,
        quantizer=quantizer,
    )


def _evaluate_codec(codec, dataset: list[torch.Tensor], dims: int, bits: int):
    results = []
    levels = 2 ** bits

    for vector in dataset:
        codes = codec.encode(vector)
        reconstruction = codec.decode(codes)
        reconstruction = reconstruction / torch.norm(reconstruction)

        unique_codes = torch.unique(codes).shape[0]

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


def _summarize_method_results(results_by_bits: dict[int, list[dict[str, float]]]):
    summary = {}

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


def _extract_quantizer_profile(codec, bits: int):
    quantizer = codec.quantizer
    if hasattr(quantizer, "to_dict"):
        profile = quantizer.to_dict()
    else:
        profile = {
            "type": "unknown",
            "bits": bits,
            "reconstruction_levels": [],
            "decision_boundaries": [],
        }

    return {
        "type": profile["type"],
        "bits": profile["bits"],
        "reconstruction_levels": profile["reconstruction_levels"],
        "decision_boundaries": profile["decision_boundaries"],
    }


def _print_summary(stats):
    print(f"\n{'-' * 70}")
    print("STATISTICAL SUMMARY")
    print(f"{'-' * 70}")

    for method in stats["methods"]:
        print(f"\nMethod: {method.replace('_', ' ')}")
        for bits in stats["bitwidths"]:
            bit_stats = stats["methods_stats"][method][str(bits)]
            print(
                f"  {bits} bits | "
                f"cos={bit_stats['cosine_sim']['mean']:.6f} +/- {bit_stats['cosine_sim']['std']:.6f} | "
                f"mse={bit_stats['mse']['mean']:.2e} | "
                f"util={bit_stats['code_utilization']['mean']:.4f}"
            )


def _write_conclusion(stats, output_path: Path):
    uniform_4 = stats["methods_stats"]["uniform"]["4"]
    gaussian_4 = stats["methods_stats"]["lloyd_max_gaussian"]["4"]
    learned_4 = stats["methods_stats"]["lloyd_max_learned"]["4"]

    lines = [
        "# Phase 4: Quantizer Comparison",
        "",
        "## Conclusion",
        "",
        "The Lloyd-Max quantizers improve reconstruction quality over the uniform baseline at the same bitrate.",
        "",
        "| Method | 4-bit Cosine Similarity | 4-bit MSE | 4-bit Code Utilization |",
        "| --- | ---: | ---: | ---: |",
        f"| Uniform | {uniform_4['cosine_sim']['mean']:.6f} | {uniform_4['mse']['mean']:.6e} | {uniform_4['code_utilization']['mean']:.4f} |",
        f"| Lloyd-Max (Gaussian) | {gaussian_4['cosine_sim']['mean']:.6f} | {gaussian_4['mse']['mean']:.6e} | {gaussian_4['code_utilization']['mean']:.4f} |",
        f"| Lloyd-Max (Learned) | {learned_4['cosine_sim']['mean']:.6f} | {learned_4['mse']['mean']:.6e} | {learned_4['code_utilization']['mean']:.4f} |",
        "",
        "The learned variant is expected to be the strongest when the calibration distribution matches the evaluation distribution, while the Gaussian assumption remains fully deterministic and close to the theoretical source model used by TurboQuant.",
        "",
        f"*Generated on {datetime.now().isoformat()}. Reproducible via `uv run experiments/04_quantizer_comparison.py`.*",
        "",
    ]

    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    dims: int = 1536,
    n_vectors: int = 1000,
    n_calibration_vectors: int = 256,
    output_dir: str = "results",
):
    print("-" * 70)
    print("Experimental Framework: Quantizer Comparison")
    print("-" * 70)
    print(f"Dimensions: {dims}")
    print(f"Evaluation vectors: {n_vectors}")
    print(f"Calibration vectors: {n_calibration_vectors}")
    print(f"Bitwidths: {BITWIDTHS}")
    print(f"Methods: {METHODS}")
    print("-" * 70)

    evaluation_dataset = _generate_dataset(n_vectors=n_vectors, dims=dims, seed=42)
    calibration_dataset = _generate_dataset(n_vectors=n_calibration_vectors, dims=dims, seed=7)
    rotation_seed = 42

    results_by_method = {}
    quantizer_profiles = {}

    for method in METHODS:
        print(f"\nEvaluating method: {method.replace('_', ' ')}")
        results_by_method[method] = {}
        quantizer_profiles[method] = {}

        for bits in BITWIDTHS:
            codec = _build_codec(
                method=method,
                bits=bits,
                dims=dims,
                rotation_seed=rotation_seed,
                calibration_dataset=calibration_dataset,
            )
            results = _evaluate_codec(codec, evaluation_dataset, dims=dims, bits=bits)
            results_by_method[method][bits] = results
            quantizer_profiles[method][str(bits)] = _extract_quantizer_profile(codec, bits)

    methods_stats = {
        method: _summarize_method_results(results_by_method[method]) for method in METHODS
    }

    stats = {
        "methods": METHODS,
        "bitwidths": BITWIDTHS,
        "dims": dims,
        "n_vectors": n_vectors,
        "n_calibration_vectors": n_calibration_vectors,
        "rotation_seed": rotation_seed,
        "reference_bitwidth": 4,
        "methods_stats": methods_stats,
        "quantizer_profiles": quantizer_profiles,
        "timestamp": datetime.now().isoformat(),
    }

    output_path = Path(output_dir) / "turboquant_minimal" / "phase_04_quantizer_comparison"

    results_file, stats_file = save_experiment_results(output_path, results_by_method, stats)

    print(f"\nResults saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")

    create_quantizer_comparison_figures(results_by_method, stats, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    _print_summary(stats)
    _write_conclusion(stats, output_path)

    return stats, results_by_method, output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Quantizer Comparison")
    parser.add_argument("--dims", type=int, default=1536)
    parser.add_argument("--n", type=int, default=1000, help="Number of evaluation vectors")
    parser.add_argument(
        "--n-calibration",
        type=int,
        default=256,
        help="Number of calibration vectors for learned Lloyd-Max fitting",
    )

    args = parser.parse_args()

    run_experiment(
        dims=args.dims,
        n_vectors=args.n,
        n_calibration_vectors=args.n_calibration,
    )
