from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray
from scipy.stats import norm

from common.plotting.publication_style import configure_style

FloatArray = NDArray[np.floating[Any]]


def create_gaussianity_analysis_figures(
    samples_by_dim: Mapping[int, FloatArray],
    stats: Mapping[str, Any],
    output_dir: str | Path,
) -> None:
    configure_style()

    figures_dir = Path(output_dir) / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    dimensions = [int(dim) for dim in stats["dimensions"]]

    _figure_01_histograms(samples_by_dim, dimensions, figures_dir)
    _figure_02_skewness(dimensions, stats, figures_dir)
    _figure_03_excess_kurtosis(dimensions, stats, figures_dir)
    _figure_04_standard_deviation(dimensions, stats, figures_dir)
    _figure_05_qq_plots(samples_by_dim, dimensions, figures_dir)


def _sample_for_plot(values: FloatArray, limit: int = 20_000) -> FloatArray:
    if values.size <= limit:
        return values

    generator = np.random.default_rng(42)
    indices = generator.choice(values.size, size=limit, replace=False)
    return values[indices]


def _figure_01_histograms(
    samples_by_dim: Mapping[int, FloatArray],
    dimensions: Sequence[int],
    figures_dir: Path,
) -> None:
    fig, axes = plt.subplots(4, 2, figsize=(13, 14))
    axes = axes.flatten()

    for ax, dim in zip(axes, dimensions, strict=False):
        samples = _sample_for_plot(samples_by_dim[dim])
        sigma = 1.0 / math.sqrt(dim)
        x_min, x_max = -4.0 * sigma, 4.0 * sigma
        grid = np.linspace(x_min, x_max, 400)

        ax.hist(samples, bins=80, density=True, alpha=0.65, label="Empirical")
        ax.plot(grid, norm.pdf(grid, loc=0.0, scale=sigma), linewidth=2, label="N(0, 1/d)")
        ax.set_title(f"d = {dim}")
        ax.set_xlim(x_min, x_max)
        ax.set_xlabel("Rotated coordinate")
        ax.set_ylabel("Density")

    for ax in axes[len(dimensions) :]:
        ax.axis("off")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False)
    fig.suptitle("Figure 01: Rotated Coordinate Histograms", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(str(figures_dir / "figure_01_histogram_gaussian_overlay.png"))
    plt.close(fig)


def _figure_02_skewness(
    dimensions: Sequence[int], stats: Mapping[str, Any], figures_dir: Path
) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    values = [stats["dimension_stats"][str(dim)]["skewness"] for dim in dimensions]

    ax.plot(dimensions, values, "o-")
    ax.axhline(0.0, color="#d62728", linestyle="--", linewidth=1)
    ax.set_xscale("log")
    ax.set_xlabel("Dimension")
    ax.set_ylabel("Skewness")
    ax.set_xticks(dimensions)
    ax.set_xticklabels([str(dim) for dim in dimensions])

    fig.suptitle("Figure 02: Dimension vs Skewness", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(figures_dir / "figure_02_dimension_vs_skewness.png"))
    plt.close(fig)


def _figure_03_excess_kurtosis(
    dimensions: Sequence[int], stats: Mapping[str, Any], figures_dir: Path
) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    values = [stats["dimension_stats"][str(dim)]["excess_kurtosis"] for dim in dimensions]

    ax.plot(dimensions, values, "o-", color="#2ca02c")
    ax.axhline(0.0, color="#d62728", linestyle="--", linewidth=1)
    ax.set_xscale("log")
    ax.set_xlabel("Dimension")
    ax.set_ylabel("Excess kurtosis")
    ax.set_xticks(dimensions)
    ax.set_xticklabels([str(dim) for dim in dimensions])

    fig.suptitle("Figure 03: Dimension vs Excess Kurtosis", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(figures_dir / "figure_03_dimension_vs_excess_kurtosis.png"))
    plt.close(fig)


def _figure_04_standard_deviation(
    dimensions: Sequence[int], stats: Mapping[str, Any], figures_dir: Path
) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    empirical = [stats["dimension_stats"][str(dim)]["std"] for dim in dimensions]
    theoretical = [1.0 / math.sqrt(dim) for dim in dimensions]

    ax.plot(dimensions, empirical, "o-", label="Empirical std")
    ax.plot(dimensions, theoretical, "s--", color="#d62728", label="1 / sqrt(d)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Dimension")
    ax.set_ylabel("Standard deviation")
    ax.set_xticks(dimensions)
    ax.set_xticklabels([str(dim) for dim in dimensions])
    ax.legend(frameon=False)

    fig.suptitle("Figure 04: Empirical vs Theoretical Standard Deviation", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(figures_dir / "figure_04_empirical_vs_theoretical_std.png"))
    plt.close(fig)


def _figure_05_qq_plots(
    samples_by_dim: Mapping[int, FloatArray],
    dimensions: Sequence[int],
    figures_dir: Path,
) -> None:
    fig, axes = plt.subplots(4, 2, figsize=(13, 14))
    axes = axes.flatten()

    for ax, dim in zip(axes, dimensions, strict=False):
        samples = np.sort(_sample_for_plot(samples_by_dim[dim]))
        sigma = 1.0 / math.sqrt(dim)
        probabilities = (np.arange(samples.size) + 0.5) / samples.size
        theoretical = norm.ppf(probabilities, loc=0.0, scale=sigma)

        ax.scatter(theoretical, samples, s=3, alpha=0.35)
        min_value = min(theoretical[0], samples[0])
        max_value = max(theoretical[-1], samples[-1])
        ax.plot([min_value, max_value], [min_value, max_value], color="#d62728", linewidth=1)
        ax.set_title(f"d = {dim}")
        ax.set_xlabel("Theoretical quantile")
        ax.set_ylabel("Empirical quantile")

    for ax in axes[len(dimensions) :]:
        ax.axis("off")

    fig.suptitle("Figure 05: QQ Plot Against N(0, 1/d)", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(str(figures_dir / "figure_05_qq_plot_gaussian.png"))
    plt.close(fig)
