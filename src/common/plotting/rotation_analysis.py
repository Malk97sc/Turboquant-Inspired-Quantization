from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import torch
from numpy.typing import NDArray

from common.plotting.publication_style import configure_style


def create_rotation_analysis_figures(
    detailed_results: Mapping[str, Sequence[Any]],
    stats: Mapping[str, Any],
    output_dir: Path,
) -> None:
    figure_dir = output_dir / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)

    configure_style()

    _figure_01_reconstruction_quality(detailed_results, figure_dir)
    _figure_02_code_utilization(detailed_results, stats["n_bits"], figure_dir)
    _figure_03_study_comparison(stats["studies"], figure_dir)


def _extract_metric(study_results: Sequence[Any], key: str) -> NDArray[np.float64]:
    return np.array([result[key] for result in study_results], dtype=np.float64)


def _figure_01_reconstruction_quality(
    detailed_results: Mapping[str, Sequence[Any]],
    output_dir: Path,
) -> None:
    rotation_results = detailed_results["vary_rotation_fixed_input"]
    input_results = detailed_results["vary_input_fixed_rotation"]

    rotation_cosine = _extract_metric(rotation_results, "cosine_sim")
    rotation_mse = _extract_metric(rotation_results, "mse")
    input_cosine = _extract_metric(input_results, "cosine_sim")
    input_mse = _extract_metric(input_results, "mse")

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].hist(rotation_cosine, bins=30, edgecolor="white", alpha=0.85, color="#1f77b4")
    axes[0, 0].set_title("Fixed Input, Vary Rotation: Cosine")
    axes[0, 0].set_xlabel("Cosine Similarity")
    axes[0, 0].set_ylabel("Frequency")

    axes[0, 1].hist(rotation_mse, bins=30, edgecolor="white", alpha=0.85, color="#d62728")
    axes[0, 1].set_title("Fixed Input, Vary Rotation: MSE")
    axes[0, 1].set_xlabel("Mean Squared Error")
    axes[0, 1].set_ylabel("Frequency")

    axes[1, 0].hist(input_cosine, bins=30, edgecolor="white", alpha=0.85, color="#2ca02c")
    axes[1, 0].set_title("Fixed Rotation, Vary Input: Cosine")
    axes[1, 0].set_xlabel("Cosine Similarity")
    axes[1, 0].set_ylabel("Frequency")

    axes[1, 1].hist(input_mse, bins=30, edgecolor="white", alpha=0.85, color="#9467bd")
    axes[1, 1].set_title("Fixed Rotation, Vary Input: MSE")
    axes[1, 1].set_xlabel("Mean Squared Error")
    axes[1, 1].set_ylabel("Frequency")

    fig.suptitle("Figure 01: Reconstruction Quality by Isolated Study", fontweight="bold")
    fig.tight_layout()
    fig.savefig(str(output_dir / "figure_01_reconstruction_quality.png"))
    plt.close(fig)


def _figure_02_code_utilization(
    detailed_results: Mapping[str, Sequence[Any]],
    n_bits: int,
    output_dir: Path,
) -> None:
    levels = 2**n_bits
    rotation_results = detailed_results["vary_rotation_fixed_input"]
    input_results = detailed_results["vary_input_fixed_rotation"]

    rotation_unique = _extract_metric(rotation_results, "unique_codes")
    input_unique = _extract_metric(input_results, "unique_codes")
    rotation_utilization = rotation_unique / levels
    input_utilization = input_unique / levels

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].hist(rotation_unique, bins=20, edgecolor="white", alpha=0.85, color="#1f77b4")
    axes[0, 0].set_title("Fixed Input, Vary Rotation: Unique Codes")
    axes[0, 0].set_xlabel("Unique Codes")
    axes[0, 0].set_ylabel("Frequency")

    axes[0, 1].hist(rotation_utilization, bins=20, edgecolor="white", alpha=0.85, color="#d62728")
    axes[0, 1].set_title("Fixed Input, Vary Rotation: Utilization")
    axes[0, 1].set_xlabel("Code Utilization")
    axes[0, 1].set_ylabel("Frequency")

    axes[1, 0].hist(input_unique, bins=20, edgecolor="white", alpha=0.85, color="#2ca02c")
    axes[1, 0].set_title("Fixed Rotation, Vary Input: Unique Codes")
    axes[1, 0].set_xlabel("Unique Codes")
    axes[1, 0].set_ylabel("Frequency")

    axes[1, 1].hist(input_utilization, bins=20, edgecolor="white", alpha=0.85, color="#9467bd")
    axes[1, 1].set_title("Fixed Rotation, Vary Input: Utilization")
    axes[1, 1].set_xlabel("Code Utilization")
    axes[1, 1].set_ylabel("Frequency")

    fig.suptitle("Figure 02: Code Utilization by Isolated Study", fontweight="bold")
    fig.tight_layout()
    fig.savefig(str(output_dir / "figure_02_code_utilization.png"))
    plt.close(fig)


def _figure_03_study_comparison(studies: Mapping[str, Any], output_dir: Path) -> None:
    labels = [
        studies["vary_rotation_fixed_input"]["label"],
        studies["vary_input_fixed_rotation"]["label"],
    ]
    cosine_means = [
        studies["vary_rotation_fixed_input"]["statistics"]["cosine_sim"]["mean"],
        studies["vary_input_fixed_rotation"]["statistics"]["cosine_sim"]["mean"],
    ]
    cosine_errors = [
        studies["vary_rotation_fixed_input"]["statistics"]["cosine_sim"]["standard_error"] * 1.96,
        studies["vary_input_fixed_rotation"]["statistics"]["cosine_sim"]["standard_error"] * 1.96,
    ]
    mse_means = [
        studies["vary_rotation_fixed_input"]["statistics"]["mse"]["mean"],
        studies["vary_input_fixed_rotation"]["statistics"]["mse"]["mean"],
    ]
    mse_errors = [
        studies["vary_rotation_fixed_input"]["statistics"]["mse"]["standard_error"] * 1.96,
        studies["vary_input_fixed_rotation"]["statistics"]["mse"]["standard_error"] * 1.96,
    ]
    unique_means = [
        studies["vary_rotation_fixed_input"]["statistics"]["unique_codes"]["mean"],
        studies["vary_input_fixed_rotation"]["statistics"]["unique_codes"]["mean"],
    ]
    unique_errors = [
        studies["vary_rotation_fixed_input"]["statistics"]["unique_codes"]["standard_error"] * 1.96,
        studies["vary_input_fixed_rotation"]["statistics"]["unique_codes"]["standard_error"] * 1.96,
    ]

    positions = np.arange(len(labels))
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))

    axes[0].bar(
        positions,
        cosine_means,
        yerr=cosine_errors,
        color=["#1f77b4", "#2ca02c"],
        alpha=0.85,
    )
    axes[0].set_xticks(positions, ["Vary Rotation", "Vary Input"])
    axes[0].set_title("Cosine Similarity")
    axes[0].set_ylabel("Mean")

    axes[1].bar(positions, mse_means, yerr=mse_errors, color=["#d62728", "#9467bd"], alpha=0.85)
    axes[1].set_xticks(positions, ["Vary Rotation", "Vary Input"])
    axes[1].set_title("MSE")
    axes[1].set_ylabel("Mean")

    axes[2].bar(
        positions,
        unique_means,
        yerr=unique_errors,
        color=["#1f77b4", "#2ca02c"],
        alpha=0.85,
    )
    axes[2].set_xticks(positions, ["Vary Rotation", "Vary Input"])
    axes[2].set_title("Unique Codes")
    axes[2].set_ylabel("Mean")

    fig.suptitle("Figure 03: Study-Level Means with 95% Confidence Intervals", fontweight="bold")
    fig.tight_layout()
    fig.savefig(str(output_dir / "figure_03_study_comparison.png"))
    plt.close(fig)


def create_single_run_figure(
    x_original: torch.Tensor,
    x_reconstructed: torch.Tensor,
    codes: torch.Tensor,
    n_bits: int,
    cos_sim: float,
    mse_val: float,
    dims: int,
    output_path: Path,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    configure_style()

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    ax1 = axes[0, 0]
    ax1.hist(codes.numpy(), bins=range(0, 2**n_bits + 1), edgecolor="black", alpha=0.7)
    ax1.set_xlabel("Code Value")
    ax1.set_ylabel("Frequency")
    ax1.set_title(f"Distribution of {n_bits}-bit Quantized Codes")

    ax2 = axes[0, 1]
    error = (x_original - x_reconstructed).abs().numpy()
    ax2.hist(error, bins=50, edgecolor="black", alpha=0.7, color="#d62728")
    ax2.set_xlabel("Absolute Error")
    ax2.set_ylabel("Frequency")
    ax2.set_title("Distribution of Reconstruction Errors")

    ax3 = axes[1, 0]
    n_plot = min(100, dims)
    x_range = range(n_plot)
    ax3.plot(x_range, x_original[:n_plot].numpy(), "-", label="Original", alpha=0.7, linewidth=1.5)
    ax3.plot(
        x_range,
        x_reconstructed[:n_plot].numpy(),
        "--",
        label="Reconstructed",
        alpha=0.7,
        linewidth=1.5,
    )
    ax3.set_xlabel("Dimension")
    ax3.set_ylabel("Value (normalized)")
    ax3.set_title(f"First {n_plot} Dimensions: Original vs Reconstructed")
    ax3.legend()

    ax4 = axes[1, 1]
    error_by_dim = (x_original - x_reconstructed).abs()
    ax4.scatter(range(dims), error_by_dim.numpy(), alpha=0.5, s=10)
    ax4.axhline(y=error.mean(), color="r", linestyle="--", label=f"Mean Error: {error.mean():.4f}")
    ax4.set_xlabel("Dimension")
    ax4.set_ylabel("Absolute Error")
    ax4.set_title("Reconstruction Error by Dimension")
    ax4.legend()

    main_title = (
        f"Quantization Analysis (dim={dims}, bits={n_bits}, "
        f"cosine={cos_sim:.4f}, mse={mse_val:.2e})"
    )
    fig.suptitle(main_title, fontweight="bold")
    fig.tight_layout()
    fig.savefig(str(output_path))
    plt.close(fig)
