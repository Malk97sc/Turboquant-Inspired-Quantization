from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt

from common.plotting.publication_style import configure_style


def create_dimension_scaling_figures(
    detailed_results: object,
    stats: Mapping[str, Any],
    output_dir: str | Path,
) -> None:
    configure_style()

    output_dir = Path(output_dir) / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    dimensions = sorted(int(k) for k in stats["dimensions"])
    dim_labels = [str(d) for d in dimensions]

    cosine_means = [stats[str(d)]["cosine_sim"]["mean"] for d in dimensions]
    cosine_stds = [stats[str(d)]["cosine_sim"]["std"] for d in dimensions]
    mse_means = [stats[str(d)]["mse"]["mean"] for d in dimensions]
    mse_stds = [stats[str(d)]["mse"]["std"] for d in dimensions]
    util_means = [stats[str(d)]["code_utilization"]["mean"] for d in dimensions]
    util_stds = [stats[str(d)]["code_utilization"]["std"] for d in dimensions]
    rotated_std_means = [stats[str(d)]["rotated_std"]["mean"] for d in dimensions]
    rotated_std_stds = [stats[str(d)]["rotated_std"]["std"] for d in dimensions]
    skewness_means = [stats[str(d)]["skewness"]["mean"] for d in dimensions]
    skewness_stds = [stats[str(d)]["skewness"]["std"] for d in dimensions]
    kurtosis_means = [stats[str(d)]["kurtosis"]["mean"] for d in dimensions]
    kurtosis_stds = [stats[str(d)]["kurtosis"]["std"] for d in dimensions]

    theoretical_stds = [1.0 / math.sqrt(d) for d in dimensions]

    _figure_01_dimension_vs_distortion(
        dimensions, dim_labels, cosine_means, cosine_stds, mse_means, mse_stds, output_dir
    )
    _figure_02_dimension_vs_gaussianity(
        dimensions, dim_labels, rotated_std_means, rotated_std_stds, theoretical_stds, output_dir
    )
    _figure_03_dimension_vs_utilization(dimensions, dim_labels, util_means, util_stds, output_dir)
    _figure_04_gaussianity_moments(
        dimensions,
        dim_labels,
        skewness_means,
        skewness_stds,
        kurtosis_means,
        kurtosis_stds,
        output_dir,
    )


def _figure_01_dimension_vs_distortion(
    dimensions: Sequence[int],
    dim_labels: Sequence[str],
    cosine_means: Sequence[float],
    cosine_stds: Sequence[float],
    mse_means: Sequence[float],
    mse_stds: Sequence[float],
    output_dir: Path,
) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))

    ax1.errorbar(dimensions, cosine_means, yerr=cosine_stds, fmt="o-", capsize=3)
    ax1.set_xscale("log")
    ax1.set_title("Mean cosine similarity")
    ax1.set_xlabel("Dimension")
    ax1.set_ylabel("Cosine similarity")
    ax1.set_xticks(dimensions)
    ax1.set_xticklabels(dim_labels)

    ax2.errorbar(dimensions, mse_means, yerr=mse_stds, fmt="s-", capsize=3, color="#d62728")
    ax2.set_xscale("log")
    ax2.set_title("Mean MSE")
    ax2.set_xlabel("Dimension")
    ax2.set_ylabel("MSE")
    ax2.set_xticks(dimensions)
    ax2.set_xticklabels(dim_labels)

    fig.suptitle("Figure 01: Dimension vs Distortion", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(str(output_dir / "figure_01_dimension_vs_distortion.png"))
    plt.close(fig)


def _figure_02_dimension_vs_gaussianity(
    dimensions: Sequence[int],
    dim_labels: Sequence[str],
    rotated_std_means: Sequence[float],
    rotated_std_stds: Sequence[float],
    theoretical_stds: Sequence[float],
    output_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.errorbar(
        dimensions,
        rotated_std_means,
        yerr=rotated_std_stds,
        fmt="o-",
        capsize=3,
        label="Empirical std (rotated coordinates)",
    )
    ax.plot(dimensions, theoretical_stds, "s--", color="#d62728", label="Theoretical: 1 / sqrt(d)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Dimension")
    ax.set_ylabel("Standard deviation")
    ax.set_xticks(dimensions)
    ax.set_xticklabels(dim_labels)
    ax.legend(frameon=False)

    fig.suptitle("Figure 02: Dimension vs Gaussianity", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(str(output_dir / "figure_02_dimension_vs_gaussianity.png"))
    plt.close(fig)


def _figure_03_dimension_vs_utilization(
    dimensions: Sequence[int],
    dim_labels: Sequence[str],
    util_means: Sequence[float],
    util_stds: Sequence[float],
    output_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(9, 5.5))

    ax.errorbar(dimensions, util_means, yerr=util_stds, fmt="o-", capsize=3, color="#2ca02c")
    ax.set_xscale("log")
    ax.set_title("Mean code utilization")
    ax.set_xlabel("Dimension")
    ax.set_ylabel("Code utilization")
    ax.set_xticks(dimensions)
    ax.set_xticklabels(dim_labels)
    ax.set_ylim(0, 1.05)

    fig.suptitle("Figure 03: Dimension vs Code Utilization", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(str(output_dir / "figure_03_dimension_vs_utilization.png"))
    plt.close(fig)


def _figure_04_gaussianity_moments(
    dimensions: Sequence[int],
    dim_labels: Sequence[str],
    skewness_means: Sequence[float],
    skewness_stds: Sequence[float],
    kurtosis_means: Sequence[float],
    kurtosis_stds: Sequence[float],
    output_dir: Path,
) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
    skew_limit = max(abs(m) + s for m, s in zip(skewness_means, skewness_stds, strict=True)) * 1.15
    kurtosis_limit = (
        max(abs(m) + s for m, s in zip(kurtosis_means, kurtosis_stds, strict=True)) * 1.15
    )

    ax1.errorbar(dimensions, skewness_means, yerr=skewness_stds, fmt="o-", capsize=3)
    ax1.axhline(0.0, linestyle="--", color="#d62728", linewidth=1)
    ax1.set_xscale("log")
    ax1.set_title("Skewness convergence")
    ax1.set_xlabel("Dimension")
    ax1.set_xticks(dimensions)
    ax1.set_xticklabels(dim_labels)
    ax1.set_ylabel("")
    ax1.tick_params(axis="y", which="major", pad=6)
    ax1.set_ylim(-skew_limit, skew_limit)
    ax1.margins(x=0.05)

    ax2.errorbar(
        dimensions, kurtosis_means, yerr=kurtosis_stds, fmt="s-", capsize=3, color="#2ca02c"
    )
    ax2.axhline(0.0, linestyle="--", color="#d62728", linewidth=1)
    ax2.set_xscale("log")
    ax2.set_title("Excess kurtosis convergence")
    ax2.set_xlabel("Dimension")
    ax2.set_xticks(dimensions)
    ax2.set_xticklabels(dim_labels)
    ax2.set_ylabel("")
    ax2.tick_params(axis="y", which="major", pad=6)
    ax2.set_ylim(-kurtosis_limit, kurtosis_limit)
    ax2.margins(x=0.05)

    fig.suptitle("Figure 04: Higher-Order Gaussianity Moments", fontweight="bold")
    fig.tight_layout(rect=(0.04, 0.03, 1, 0.96), h_pad=1.2)
    fig.savefig(str(output_dir / "figure_04_gaussianity_moments.png"))
    plt.close(fig)
