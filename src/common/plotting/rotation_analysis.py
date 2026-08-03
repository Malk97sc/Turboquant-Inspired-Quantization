from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import torch
from numpy.typing import NDArray
from scipy.stats import pearsonr

from common.plotting.publication_style import configure_style


def create_rotation_analysis_figures(
    detailed_results: Sequence[Any],
    stats: Mapping[str, Any],
    output_dir: Path,
) -> None:
    """Generate three publication-quality figures from experimental results.

    Figure 01: Reconstruction quality (cosine similarity + MSE histograms)
    Figure 02: Codebook utilization (unique codes + utilization histograms)
    Figure 03: Quality vs utilization scatter with Pearson correlation

    All figures saved to `output_dir` as PNG files.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    configure_style()

    n_bits = stats["n_bits"]
    levels = 2**n_bits

    cosine_sims = np.array([r["cosine_sim"] for r in detailed_results])
    mses = np.array([r["mse"] for r in detailed_results])
    unique_codes = np.array([r["unique_codes"] for r in detailed_results])
    code_utilizations = unique_codes / levels

    _figure_01_reconstruction_quality(cosine_sims, mses, output_dir)
    _figure_02_code_utilization(unique_codes, code_utilizations, output_dir)
    _figure_03_utilization_vs_quality(code_utilizations, cosine_sims, output_dir)


def _figure_01_reconstruction_quality(
    cosine_sims: NDArray[np.float64], mses: NDArray[np.float64], output_dir: Path
) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.hist(cosine_sims, bins=30, edgecolor="white", alpha=0.85, color="#1f77b4")
    ax1.set_xlabel("Cosine Similarity")
    ax1.set_ylabel("Frequency")
    ax1.set_title("Cosine Similarity Distribution")

    ax2.hist(mses, bins=30, edgecolor="white", alpha=0.85, color="#d62728")
    ax2.set_xlabel("Mean Squared Error")
    ax2.set_ylabel("Frequency")
    ax2.set_title("MSE Distribution")

    fig.suptitle("Figure 01: Reconstruction Quality", fontweight="bold")
    fig.tight_layout()
    fig.savefig(str(output_dir / "figure_01_reconstruction_quality.png"))
    plt.close(fig)


def _figure_02_code_utilization(
    unique_codes: NDArray[np.int64],
    code_utilizations: NDArray[np.float64],
    output_dir: Path,
) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.hist(unique_codes, bins=30, edgecolor="white", alpha=0.85, color="#2ca02c")
    ax1.set_xlabel("Unique Codes")
    ax1.set_ylabel("Frequency")
    ax1.set_title("Unique Codes per Experiment")

    ax2.hist(code_utilizations, bins=30, edgecolor="white", alpha=0.85, color="#9467bd")
    ax2.set_xlabel("Code Utilization (unique / 2^n_bits)")
    ax2.set_ylabel("Frequency")
    ax2.set_title("Code Utilization Distribution")

    fig.suptitle("Figure 02: Codebook Utilization", fontweight="bold")
    fig.tight_layout()
    fig.savefig(str(output_dir / "figure_02_code_utilization.png"))
    plt.close(fig)


def _figure_03_utilization_vs_quality(
    code_utilizations: NDArray[np.float64],
    cosine_sims: NDArray[np.float64],
    output_dir: Path,
) -> None:
    r, p = pearsonr(code_utilizations, cosine_sims)

    fig, ax = plt.subplots(figsize=(8, 6))

    ax.scatter(code_utilizations, cosine_sims, alpha=0.6, s=40, c="#1f77b4", edgecolors="white")

    z = np.polyfit(code_utilizations, cosine_sims, 1)
    p_line = np.poly1d(z)
    x_line = np.linspace(code_utilizations.min(), code_utilizations.max(), 100)
    ax.plot(
        x_line,
        p_line(x_line),
        "--",
        color="#d62728",
        linewidth=1.5,
        label=f"r = {r:.4f} (p = {p:.4f})",
    )

    ax.set_xlabel("Code Utilization")
    ax.set_ylabel("Cosine Similarity")
    ax.set_title("Figure 03: Utilization vs Quality", fontweight="bold")
    ax.legend()

    fig.tight_layout()
    fig.savefig(str(output_dir / "figure_03_utilization_vs_quality.png"))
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
    """Generate a 2x2 diagnostic plot for a single experiment run.

    Panels: code distribution, reconstruction error, signal overlay, per-dim error.
    Intended for quick visual inspection during development.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    configure_style()

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    # code distribution
    ax1 = axes[0, 0]
    ax1.hist(codes.numpy(), bins=range(0, 2**n_bits + 1), edgecolor="black", alpha=0.7)
    ax1.set_xlabel("Code Value")
    ax1.set_ylabel("Frequency")
    ax1.set_title(f"Distribution of {n_bits}-bit Quantized Codes")

    # error distribution
    ax2 = axes[0, 1]
    error = (x_original - x_reconstructed).abs().numpy()
    ax2.hist(error, bins=50, edgecolor="black", alpha=0.7, color="#d62728")
    ax2.set_xlabel("Absolute Error")
    ax2.set_ylabel("Frequency")
    ax2.set_title("Distribution of Reconstruction Errors")

    # first 100 dims overlay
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

    # per-dim error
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
