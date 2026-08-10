from __future__ import annotations

from datetime import datetime
from pathlib import Path

import torch

from common.cli import create_experiment_parser, positive_int
from common.io import save_experiment_results
from common.metrics import cosine_similarity, mse
from common.plotting import create_rotation_analysis_figures, create_single_run_figure
from common.statistics import ExperimentMeasurement, ExperimentStats, summarize_experiments
from turboquant_minimal.codec import MinTurboQuant


class RotationResult(ExperimentMeasurement):
    code_utilization: float
    logical_storage_bits: int
    fp32_storage_bits: int
    compression_ratio: float
    seed: int | None
    dims: int
    n_bits: int


def _print_summary(stats: ExperimentStats) -> None:
    """Print human-readable statistical summary to stdout."""
    n = stats["n_experiments"]

    print(f"STATISTICAL SUMMARY ({n} experiments)")
    print(f"{'-' * 70}\n")

    cs = stats["cosine_sim"]
    print("Cosine Similarity:")
    print(f"Mean: {cs['mean']:.6f} +/- {cs['std']:.6f}")
    print(f"Median: {cs['median']:.6f}")
    print(f"Range: [{cs['min']:.6f}, {cs['max']:.6f}]")
    print(f"IQR: [{cs['q25']:.6f}, {cs['q75']:.6f}]")

    ms = stats["mse"]
    print("\nMean Squared Error:")
    print(f"Mean: {ms['mean']:.2e} +/- {ms['std']:.2e}")
    print(f"Median: {ms['median']:.2e}")
    print(f"Range: [{ms['min']:.2e}, {ms['max']:.2e}]")
    print(f"IQR: [{ms['q25']:.2e}, {ms['q75']:.2e}]")

    uc = stats["unique_codes"]
    levels = 2 ** stats["n_bits"]
    print(f"\nUnique Codes (out of {levels}):")
    print(f"Mean: {uc['mean']:.1f}")
    print(f"Range: [{uc['min']}, {uc['max']}]")
    print(f"{'-' * 70}\n")


def run_single_experiment(
    dims: int = 512,
    n_bits: int = 4,
    seed: int | None = None,
    verbose: bool = False,
) -> RotationResult:
    """Execute a single rotation analysis experiment.

    Generates a random vector, encodes via TurboQuant, decodes,
    and returns reconstruction metrics plus codebook utilization.
    """
    x = torch.randn(dims)

    codec = MinTurboQuant(dim=dims, n_bits=n_bits, seed=seed, show_stats=verbose)

    codes = codec.encode(x)
    x_hat = codec.decode(codes)

    x_norm = x / torch.norm(x)
    x_hat_norm = x_hat / torch.norm(x_hat)

    cos_sim = cosine_similarity(x_norm, x_hat_norm)
    mse_val = mse(x_norm, x_hat_norm)
    unique = torch.unique(codes).shape[0]

    levels = 2**n_bits
    code_utilization = unique / levels
    logical_storage_bits = dims * n_bits
    fp32_storage_bits = dims * 32
    compression_ratio = fp32_storage_bits / logical_storage_bits

    metrics = RotationResult(
        cosine_sim=cos_sim,
        mse=mse_val,
        unique_codes=unique,
        code_utilization=code_utilization,
        logical_storage_bits=logical_storage_bits,
        fp32_storage_bits=fp32_storage_bits,
        compression_ratio=compression_ratio,
        seed=seed,
        dims=dims,
        n_bits=n_bits,
    )

    if verbose:
        print(
            f"[seed={seed}] cosine={cos_sim:.6f}, mse={mse_val:.2e}, "
            f"unique_codes={unique}, util={code_utilization:.4f}"
        )

    return metrics


def run_experimental(
    dims: int = 512,
    n_bits: int = 4,
    n_experiments: int = 20,
    output_dir: str | Path = "results",
) -> tuple[dict[str, object], list[RotationResult], Path]:
    """Execute multiple experiments, aggregate statistics, persist, and plot.

    Orchestration only. Delegates:
      - statistics  -> common.statistics.summarize_experiments
      - persistence -> common.io.save_experiment_results
      - plotting    -> common.plotting.rotation_analysis
    """
    print(f"\n{'-' * 70}")
    print("Experimental Framework: Rotation Analysis")
    print(f"{'-' * 70}")
    print(f"Dimensions: {dims}")
    print(f"Quantization bits: {n_bits}")
    print(f"Number of experiments: {n_experiments}")
    print(f"{'-' * 70}\n")

    results: list[RotationResult] = []
    for i in range(n_experiments):
        seed = i
        metrics = run_single_experiment(dims=dims, n_bits=n_bits, seed=seed, verbose=True)
        results.append(metrics)

    stats = summarize_experiments(results, dims=dims, n_bits=n_bits, n_experiments=n_experiments)
    _print_summary(stats)
    stats_payload: dict[str, object] = {
        **stats,
        "timestamp": datetime.now().isoformat(),
        "uniform_assignment": "nearest_reconstruction_level",
    }

    exp_name = f"rotation_analysis_nearest_{dims}d_{n_bits}b"
    output_path = Path(output_dir) / "turboquant_inspired" / exp_name

    results_file, stats_file = save_experiment_results(output_path, results, stats_payload)
    print(f"Results saved to: {output_path}")
    print(f"  {results_file.name} (all {n_experiments} runs)")
    print(f"  {stats_file.name} (aggregated stats)")

    create_rotation_analysis_figures(results, stats_payload, output_path)
    print(f"Figures saved to: {output_path}")

    return stats_payload, results, output_path


def main(dims: int = 512, n_bits: int = 4, output_dir: str | Path = "results") -> None:
    """Single-run diagnostic: encode/decode one vector and produce a 2x2 plot."""
    x = torch.randn(dims)

    codec = MinTurboQuant(dim=dims, n_bits=n_bits, seed=42, show_stats=True)

    codes = codec.encode(x)

    print(torch.unique(codes))

    x_hat = codec.decode(codes)

    x_norm = x / torch.norm(x)
    x_hat_norm = x_hat / torch.norm(x_hat)

    cos_sim = cosine_similarity(x_norm, x_hat_norm)
    mse_val = mse(x_norm, x_hat_norm)

    print("cosine: ", cos_sim)
    print("mse: ", mse_val)

    output_path = Path(output_dir) / "turboquant_inspired" / "rotation_single_run_nearest"
    output_path.mkdir(parents=True, exist_ok=True)

    create_single_run_figure(
        x_original=x_norm,
        x_reconstructed=x_hat_norm,
        codes=codes,
        n_bits=n_bits,
        cos_sim=cos_sim,
        mse_val=mse_val,
        dims=dims,
        output_path=output_path / "01_rotation_analysis_single.png",
    )
    print(f"Single-run plot saved to: {output_path}")


if __name__ == "__main__":
    parser = create_experiment_parser("Rotation Analysis Experiment")
    parser.add_argument("--dims", type=positive_int, default=512, help="Vector dimension")
    parser.add_argument("--bits", type=positive_int, default=4, help="Quantization bits")
    parser.add_argument("--single", action="store_true", help="Run single experiment")
    parser.add_argument(
        "--n", type=positive_int, default=10, help="Number of experiments in framework mode"
    )

    args = parser.parse_args()

    if args.single:
        print("Running single experiment...")
        main(args.dims, args.bits, args.output_dir)
    else:
        print("Running experimental framework...")
        run_experimental(args.dims, args.bits, args.n, args.output_dir)
