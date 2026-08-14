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
    "uniform": "Uniform",
    "lloyd_max": "Lloyd-Max",
    "turboquant": "TurboQuant",
    "turboquant_plus": "Norm-Calibrated TurboQuant",
}

DATA_MODEL_LABELS = {
    "gaussian": "Gaussian source",
    "sparse": "Sparse source",
}


def create_turboquant_reproduction_figures(
    stats: Mapping[str, Any], output_dir: str | Path
) -> None:
    configure_style()

    figures_dir = Path(output_dir) / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    bitwidths = [int(bits) for bits in stats["bitwidths"]]
    data_models = stats["data_models"]
    methods = stats["methods"]
    results_stats = stats["results_stats"]

    _figure_01_mse(bitwidths, data_models, methods, results_stats, figures_dir)
    _figure_02_cosine_similarity(bitwidths, data_models, methods, results_stats, figures_dir)
    _figure_03_mse_gain(bitwidths, data_models, methods, results_stats, figures_dir)
    _figure_04_reconstruction_norm(bitwidths, data_models, methods, results_stats, figures_dir)


def _finish_figure(fig: Figure, figures_dir: Path, filename: str) -> None:
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(str(figures_dir / filename))
    plt.close(fig)


def _subplots_for_models(title: str) -> tuple[Figure, NDArray[Any]]:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=False)
    fig.suptitle(title, y=0.99, fontweight="bold")
    return fig, axes


def _plot_metric(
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


def _figure_01_mse(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 01: Reconstruction MSE")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_metric(ax, bitwidths, results_stats[model], methods, "mse", "MSE")
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_yscale("log")
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=4,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_01_mse.png")


def _figure_02_cosine_similarity(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 02: Cosine Similarity")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_metric(
            ax,
            bitwidths,
            results_stats[model],
            methods,
            "cosine_sim",
            "Cosine similarity",
        )
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_ylim(0, 1.02)
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=4,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_02_cosine_similarity.png")


def _figure_03_mse_gain(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 03: MSE Gain Over Uniform")

    for ax, model in zip(axes, data_models, strict=False):
        baseline = results_stats[model]["uniform"]
        for method in methods:
            values = []
            for bits in bitwidths:
                mse_uniform = baseline[str(bits)]["mse"]["mean"]
                mse_method = results_stats[model][method][str(bits)]["mse"]["mean"]
                values.append(mse_uniform / mse_method if mse_method > 0 else 0.0)
            ax.plot(bitwidths, values, "o-", label=METHOD_LABELS[method])
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.set_xlabel("Bitwidth")
        ax.set_ylabel("Uniform MSE / Method MSE")
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=4,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_03_mse_gain.png")


def _figure_04_reconstruction_norm(
    bitwidths: Sequence[int],
    data_models: Sequence[str],
    methods: Sequence[str],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, axes = _subplots_for_models("Figure 04: Reconstruction Norm")

    for ax, model in zip(axes, data_models, strict=False):
        _plot_metric(
            ax,
            bitwidths,
            results_stats[model],
            methods,
            "reconstruction_norm",
            "Mean reconstruction norm",
        )
        ax.set_title(DATA_MODEL_LABELS[model])
        ax.axhline(1.0, color="#d62728", linestyle="--", label="Target norm")
        max_norm = max(
            results_stats[model][method][str(bits)]["reconstruction_norm"]["mean"]
            for method in methods
            for bits in bitwidths
        )
        ax.set_ylim(0, max(1.25, max_norm * 1.05))
        ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=5,
        frameon=False,
    )
    _finish_figure(fig, figures_dir, "figure_04_reconstruction_norm.png")
