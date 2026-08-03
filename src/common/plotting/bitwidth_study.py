from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt

from common.plotting.publication_style import configure_style


def create_bitwidth_study_figures(
    detailed_results: object,
    stats: Mapping[str, Any],
    output_dir: str | Path,
) -> None:
    """Generate publication-style figures for the bitwidth study."""
    configure_style()

    output_dir = Path(output_dir) / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    bitwidths = sorted(int(k) for k in stats["bitwidths"])
    cosine_means = [stats[str(b)]["cosine_sim"]["mean"] for b in bitwidths]
    cosine_stds = [stats[str(b)]["cosine_sim"]["std"] for b in bitwidths]
    mse_means = [stats[str(b)]["mse"]["mean"] for b in bitwidths]
    mse_stds = [stats[str(b)]["mse"]["std"] for b in bitwidths]
    rel_means = [stats[str(b)]["relative_l2_error"]["mean"] for b in bitwidths]
    rel_stds = [stats[str(b)]["relative_l2_error"]["std"] for b in bitwidths]
    util_means = [stats[str(b)]["code_utilization"]["mean"] for b in bitwidths]
    util_stds = [stats[str(b)]["code_utilization"]["std"] for b in bitwidths]
    compression = [stats[str(b)]["compression_ratio"] for b in bitwidths]

    _figure_01_reconstruction_trends(
        bitwidths,
        cosine_means,
        cosine_stds,
        mse_means,
        mse_stds,
        rel_means,
        rel_stds,
        output_dir,
    )
    _figure_02_quality_vs_utilization(
        bitwidths,
        cosine_means,
        cosine_stds,
        util_means,
        util_stds,
        output_dir,
    )
    _figure_03_mse_decay(bitwidths, mse_means, output_dir)
    _figure_04_compression_ratio(bitwidths, compression, output_dir)


def _figure_01_reconstruction_trends(
    bitwidths: Sequence[int],
    cosine_means: Sequence[float],
    cosine_stds: Sequence[float],
    mse_means: Sequence[float],
    mse_stds: Sequence[float],
    rel_means: Sequence[float],
    rel_stds: Sequence[float],
    output_dir: Path,
) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))

    axes[0].errorbar(bitwidths, cosine_means, yerr=cosine_stds, fmt="o-", capsize=3)
    axes[0].set_title("Cosine similarity")
    axes[0].set_xlabel("Bitwidth")
    axes[0].set_ylabel("Cosine similarity")
    axes[0].set_xticks(bitwidths)
    axes[0].set_ylim(0.45, 1.02)

    axes[1].errorbar(bitwidths, mse_means, yerr=mse_stds, fmt="o-", capsize=3)
    axes[1].set_title("MSE")
    axes[1].set_xlabel("Bitwidth")
    axes[1].set_ylabel("MSE")
    axes[1].set_yscale("log")
    axes[1].set_xticks(bitwidths)

    axes[2].errorbar(bitwidths, rel_means, yerr=rel_stds, fmt="o-", capsize=3)
    axes[2].set_title("Relative L2 error")
    axes[2].set_xlabel("Bitwidth")
    axes[2].set_ylabel("Relative L2 error")
    axes[2].set_xticks(bitwidths)
    axes[2].set_ylim(0.0, 1.05)

    fig.suptitle("Figure 01: Reconstruction and Distortion Trends", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_01_reconstruction_trends.png"))
    plt.close(fig)


def _figure_02_quality_vs_utilization(
    bitwidths: Sequence[int],
    cosine_means: Sequence[float],
    cosine_stds: Sequence[float],
    util_means: Sequence[float],
    util_stds: Sequence[float],
    output_dir: Path,
) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), sharex=True)

    ax1.errorbar(
        bitwidths, cosine_means, yerr=cosine_stds, fmt="o-", capsize=3, label="Cosine similarity"
    )
    ax1.set_title("Cosine similarity")
    ax1.set_xlabel("Bitwidth")
    ax1.set_ylabel("Cosine similarity")
    ax1.set_xticks(bitwidths)
    ax1.set_ylim(0.4, 1.02)
    ax1.legend(frameon=False, loc="lower right")

    ax2.errorbar(
        bitwidths,
        util_means,
        yerr=util_stds,
        fmt="s--",
        capsize=3,
        color="#d62728",
        label="Code utilization",
    )
    ax2.set_title("Code utilization")
    ax2.set_xlabel("Bitwidth")
    ax2.set_ylabel("Code utilization")
    ax2.set_xticks(bitwidths)
    ax2.set_ylim(0.5, 1.0)
    ax2.legend(frameon=False, loc="lower left")

    fig.suptitle("Figure 02: Quality vs Utilization", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(str(output_dir / "figure_02_quality_vs_utilization.png"))
    plt.close(fig)


def _figure_03_mse_decay(
    bitwidths: Sequence[int], mse_means: Sequence[float], output_dir: Path
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.semilogy(bitwidths, mse_means, "o-", label="MSE")
    ax.set_xlabel("Bitwidth")
    ax.set_ylabel("MSE")
    ax.set_xticks(bitwidths)
    ax.legend(frameon=False)

    fig.suptitle("Figure 03: Exponential Distortion Decay", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_03_mse_decay.png"))
    plt.close(fig)


def _figure_04_compression_ratio(
    bitwidths: Sequence[int], compression: Sequence[float], output_dir: Path
) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))

    bars = ax.bar([str(b) for b in bitwidths], compression)
    ax.set_xlabel("Bitwidth")
    ax.set_ylabel("Compression ratio")
    ax.bar_label(bars, fmt="%.1f", padding=3)

    fig.suptitle("Figure 04: Compression Ratio", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_04_compression_ratio.png"))
    plt.close(fig)
