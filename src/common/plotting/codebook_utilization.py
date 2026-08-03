from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from numpy.typing import NDArray

from common.plotting.publication_style import configure_style

METHOD_LABELS = {
    "no_rotation": "No Rotation",
    "random_rotation": "Rotation",
}

DATA_MODEL_LABELS = {
    "gaussian": "Gaussian source",
    "sparse": "Sparse source",
}


def create_codebook_utilization_figures(stats: Mapping[str, Any], output_dir: str | Path) -> None:
    configure_style()

    figures_dir = Path(output_dir) / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    bitwidths = [int(bits) for bits in stats["bitwidths"]]
    data_models = stats["data_models"]
    methods = stats["methods"]
    results_stats = stats["results_stats"]

    _figure_01_entropy(bitwidths, data_models, methods, results_stats, figures_dir)
    _figure_02_effective_utilization(bitwidths, data_models, methods, results_stats, figures_dir)
    _figure_03_mean_code_utilization(bitwidths, data_models, methods, results_stats, figures_dir)
    _figure_04_quantization_efficiency(bitwidths, data_models, methods, results_stats, figures_dir)


def _subplots_for_models(title: str) -> tuple[Figure, NDArray[Any]]:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=False)
    fig.suptitle(title, y=0.99, fontweight="bold")
    return fig, axes


def _plot_model_lines(
    ax: Axes,
    bitwidths: Sequence[int],
    model_stats: Mapping[str, Any],
    methods: Sequence[str],
    metric_key: str,
    ylabel: str,
) -> None:
    for method in methods:
        values = [model_stats[method][str(bits)][metric_key]["mean"] for bits in bitwidths]
        ax.plot(bitwidths, values, "o-", label=METHOD_LABELS[method])

    ax.set_xticks(bitwidths)
    ax.set_xlabel("Bitwidth")
    ax.set_ylabel(ylabel)


def _finish_figure(fig: Figure, figures_dir: Path, filename: str) -> None:
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(str(figures_dir / filename))
    plt.close(fig)


def _figure_01_entropy(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 01: Code Entropy")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_model_lines(
            ax,
            bitwidths,
            results_stats[model],
            methods,
            "entropy_bits",
            "Entropy (bits)",
        )
        ax.plot(
            bitwidths,
            bitwidths,
            "s--",
            color="#d62728",
            label="Maximum entropy",
        )
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_ylim(0, max(bitwidths) * 1.05)
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=3,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_01_code_entropy.png")


def _figure_02_effective_utilization(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 02: Effective Code Utilization")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_model_lines(
            ax,
            bitwidths,
            results_stats[model],
            methods,
            "effective_code_utilization",
            "Effective utilization",
        )
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_ylim(0, 1.05)
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=2,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_02_effective_utilization.png")


def _figure_03_mean_code_utilization(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 03: Mean Code Utilization")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_model_lines(
            ax,
            bitwidths,
            results_stats[model],
            methods,
            "vector_code_utilization",
            "Utilization",
        )
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_ylim(0, 1.05)
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=2,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_03_mean_code_utilization.png")


def _figure_04_quantization_efficiency(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 04: Quantization Efficiency")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_model_lines(
            ax,
            bitwidths,
            results_stats[model],
            methods,
            "quantization_efficiency",
            "Entropy / bitwidth",
        )
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_ylim(0, 1.05)
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=2,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_04_quantization_efficiency.png")
