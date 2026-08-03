from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt

from common.plotting.publication_style import configure_style


def create_quantizer_comparison_figures(
    detailed_results: object,
    stats: Mapping[str, Any],
    output_dir: str | Path,
) -> None:
    configure_style()

    output_dir = Path(output_dir) / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    methods = stats["methods"]
    bitwidths = [int(b) for b in stats["bitwidths"]]

    metric_stats = {method: stats["methods_stats"][method] for method in methods}

    _figure_01_reconstruction_metrics(methods, bitwidths, metric_stats, output_dir)
    _figure_02_rate_distortion(methods, bitwidths, metric_stats, output_dir)
    _figure_03_code_utilization(methods, bitwidths, metric_stats, output_dir)
    _figure_04_reconstruction_levels(stats, output_dir)


def _figure_01_reconstruction_metrics(
    methods: Sequence[str],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    output_dir: Path,
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for method in methods:
        cosine_means = [metric_stats[method][str(bits)]["cosine_sim"]["mean"] for bits in bitwidths]
        cosine_stds = [metric_stats[method][str(bits)]["cosine_sim"]["std"] for bits in bitwidths]
        mse_means = [metric_stats[method][str(bits)]["mse"]["mean"] for bits in bitwidths]
        mse_stds = [metric_stats[method][str(bits)]["mse"]["std"] for bits in bitwidths]

        axes[0].errorbar(
            bitwidths,
            cosine_means,
            yerr=cosine_stds,
            fmt="o-",
            capsize=3,
            label=method.replace("_", " "),
        )
        axes[1].errorbar(
            bitwidths,
            mse_means,
            yerr=mse_stds,
            fmt="o-",
            capsize=3,
            label=method.replace("_", " "),
        )

    axes[0].set_title("Cosine similarity")
    axes[0].set_xlabel("Bitwidth")
    axes[0].set_ylabel("Cosine similarity")
    axes[0].set_xticks(bitwidths)
    axes[0].set_ylim(0.45, 1.01)
    axes[0].legend(frameon=False)

    axes[1].set_title("MSE")
    axes[1].set_xlabel("Bitwidth")
    axes[1].set_ylabel("MSE")
    axes[1].set_yscale("log")
    axes[1].set_xticks(bitwidths)
    axes[1].legend(frameon=False)

    fig.suptitle("Figure 01: Reconstruction Metrics", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_01_reconstruction_metrics.png"))
    plt.close(fig)


def _figure_02_rate_distortion(
    methods: Sequence[str],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    output_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))

    for method in methods:
        ratios = [metric_stats[method][str(bits)]["compression_ratio"] for bits in bitwidths]
        mses = [metric_stats[method][str(bits)]["mse"]["mean"] for bits in bitwidths]
        ax.plot(ratios, mses, "o-", label=method.replace("_", " "))

    ax.set_xlabel("Compression ratio")
    ax.set_ylabel("MSE")
    ax.set_yscale("log")
    ax.invert_xaxis()
    ax.legend(frameon=False)

    fig.suptitle("Figure 02: Rate-Distortion Tradeoff", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_02_rate_distortion.png"))
    plt.close(fig)


def _figure_03_code_utilization(
    methods: Sequence[str],
    bitwidths: Sequence[int],
    metric_stats: Mapping[str, Any],
    output_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))

    for method in methods:
        util_means = [
            metric_stats[method][str(bits)]["code_utilization"]["mean"] for bits in bitwidths
        ]
        util_stds = [
            metric_stats[method][str(bits)]["code_utilization"]["std"] for bits in bitwidths
        ]
        ax.errorbar(
            bitwidths,
            util_means,
            yerr=util_stds,
            fmt="o-",
            capsize=3,
            label=method.replace("_", " "),
        )

    ax.set_xlabel("Bitwidth")
    ax.set_ylabel("Code utilization")
    ax.set_xticks(bitwidths)
    ax.set_ylim(0.4, 1.02)
    ax.legend(frameon=False)

    fig.suptitle("Figure 03: Code Utilization", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_03_code_utilization.png"))
    plt.close(fig)


def _figure_04_reconstruction_levels(stats: Mapping[str, Any], output_dir: Path) -> None:
    reference_bitwidth = str(stats["reference_bitwidth"])
    profiles = {
        method: stats["quantizer_profiles"][method][reference_bitwidth]
        for method in stats["methods"]
    }

    fig, ax = plt.subplots(figsize=(11, 5))

    for method, profile in profiles.items():
        levels = profile["reconstruction_levels"]
        ax.plot(
            range(len(levels)), levels, marker="o", linewidth=1.2, label=method.replace("_", " ")
        )

    ax.set_xlabel("Code index")
    ax.set_ylabel("Reconstruction level")
    ax.legend(frameon=False)

    fig.suptitle(
        f"Figure 04: Reconstruction Levels at {reference_bitwidth} bits",
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(str(output_dir / "figure_04_reconstruction_levels.png"))
    plt.close(fig)
