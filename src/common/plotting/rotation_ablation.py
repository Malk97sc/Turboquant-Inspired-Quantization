from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from numpy.typing import NDArray

from common.plotting.publication_style import configure_style

METHOD_LABELS = {
    "no_rotation": "No Rotation",
    "random_rotation": "Rotation",
}


def create_rotation_ablation_figures(
    results_by_method: Mapping[str, Any], stats: Mapping[str, Any], output_dir: str | Path
) -> None:
    configure_style()

    figures_dir = Path(output_dir) / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    dimensions = [int(dim) for dim in stats["dimensions"]]
    bitwidths = [int(bits) for bits in stats["bitwidths"]]
    methods = stats["methods"]
    metric_stats = stats["methods_stats"]

    _figure_01_bitwidth_vs_mse(methods, dimensions, bitwidths, metric_stats, figures_dir)
    _figure_02_bitwidth_vs_cosine(methods, dimensions, bitwidths, metric_stats, figures_dir)
    _figure_03_bitwidth_vs_relative_l2(methods, dimensions, bitwidths, metric_stats, figures_dir)
    _figure_04_rate_distortion(methods, dimensions, bitwidths, metric_stats, figures_dir)


def _dimension_axes(title: str) -> tuple[Figure, NDArray[Any]]:
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), sharex=True)
    fig.suptitle(title, fontweight="bold", y=0.965)
    return fig, axes.flatten()


def _metric_values(
    metric_stats: Mapping[str, Any],
    method: str,
    dim: int,
    bitwidths: Sequence[int],
    metric: str,
) -> list[float]:
    return [metric_stats[method][str(dim)][str(bits)][metric]["mean"] for bits in bitwidths]


def _metric_errors(
    metric_stats: Mapping[str, Any],
    method: str,
    dim: int,
    bitwidths: Sequence[int],
    metric: str,
) -> list[float]:
    return [metric_stats[method][str(dim)][str(bits)][metric]["std"] for bits in bitwidths]


def _finish_dimension_figure(
    fig: Figure,
    axes: NDArray[Any],
    dimensions: Sequence[int],
    figures_dir: Path,
    filename: str,
) -> None:
    for ax in axes[len(dimensions) :]:
        ax.axis("off")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.93),
        ncol=2,
        frameon=False,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(str(figures_dir / filename))
    plt.close(fig)


def _figure_01_bitwidth_vs_mse(
    methods: Sequence[str],
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _dimension_axes("Figure 01: Bitwidth vs MSE")

    for ax, dim in zip(axes, dimensions, strict=False):
        for method in methods:
            ax.errorbar(
                bitwidths,
                _metric_values(metric_stats, method, dim, bitwidths, "mse"),
                yerr=_metric_errors(metric_stats, method, dim, bitwidths, "mse"),
                fmt="o-",
                capsize=3,
                label=METHOD_LABELS[method],
            )
        ax.set_title(f"d = {dim}")
        ax.set_xlabel("Bitwidth")
        ax.set_ylabel("MSE")
        ax.set_yscale("log")
        ax.set_xticks(bitwidths)

    _finish_dimension_figure(
        fig,
        axes,
        dimensions,
        figures_dir,
        "figure_01_bitwidth_vs_mse.png",
    )


def _figure_02_bitwidth_vs_cosine(
    methods: Sequence[str],
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _dimension_axes("Figure 02: Bitwidth vs Cosine Similarity")

    for ax, dim in zip(axes, dimensions, strict=False):
        for method in methods:
            ax.errorbar(
                bitwidths,
                _metric_values(metric_stats, method, dim, bitwidths, "cosine_sim"),
                yerr=_metric_errors(metric_stats, method, dim, bitwidths, "cosine_sim"),
                fmt="o-",
                capsize=3,
                label=METHOD_LABELS[method],
            )
        ax.set_title(f"d = {dim}")
        ax.set_xlabel("Bitwidth")
        ax.set_ylabel("Cosine similarity")
        ax.set_xticks(bitwidths)
        ax.set_ylim(0.0, 1.02)

    _finish_dimension_figure(
        fig,
        axes,
        dimensions,
        figures_dir,
        "figure_02_bitwidth_vs_cosine_similarity.png",
    )


def _figure_03_bitwidth_vs_relative_l2(
    methods: Sequence[str],
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _dimension_axes("Figure 03: Bitwidth vs Relative L2 Error")

    for ax, dim in zip(axes, dimensions, strict=False):
        for method in methods:
            ax.errorbar(
                bitwidths,
                _metric_values(metric_stats, method, dim, bitwidths, "relative_l2_error"),
                yerr=_metric_errors(metric_stats, method, dim, bitwidths, "relative_l2_error"),
                fmt="o-",
                capsize=3,
                label=METHOD_LABELS[method],
            )
        ax.set_title(f"d = {dim}")
        ax.set_xlabel("Bitwidth")
        ax.set_ylabel("Relative L2 error")
        ax.set_xticks(bitwidths)

    _finish_dimension_figure(
        fig,
        axes,
        dimensions,
        figures_dir,
        "figure_03_bitwidth_vs_relative_l2_error.png",
    )


def _figure_04_rate_distortion(
    methods: Sequence[str],
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _dimension_axes("Figure 04: Rate-Distortion Comparison")

    for ax, dim in zip(axes, dimensions, strict=False):
        for method in methods:
            ratios = [
                metric_stats[method][str(dim)][str(bits)]["compression_ratio"] for bits in bitwidths
            ]
            mses = _metric_values(metric_stats, method, dim, bitwidths, "mse")
            ax.plot(ratios, mses, "o-", label=METHOD_LABELS[method])
        ax.set_title(f"d = {dim}")
        ax.set_xlabel("Compression ratio")
        ax.set_ylabel("MSE")
        ax.set_yscale("log")
        ax.invert_xaxis()

    _finish_dimension_figure(
        fig,
        axes,
        dimensions,
        figures_dir,
        "figure_04_rate_distortion_comparison.png",
    )
