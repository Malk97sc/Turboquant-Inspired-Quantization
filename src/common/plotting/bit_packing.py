from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from common.plotting.publication_style import configure_style

BITWIDTH_LABELS = {
    2: "2-bit packing",
    4: "4-bit packing",
    8: "8-bit packing",
}


def _bitwidth_label(bits: int) -> str:
    return BITWIDTH_LABELS.get(bits, f"{bits}-bit packing")


def create_bit_packing_figures(stats: Mapping[str, Any], output_dir: str | Path) -> None:
    configure_style()

    figures_dir = Path(output_dir) / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    dimensions = [int(dim) for dim in stats["dimensions"]]
    bitwidths = [int(bits) for bits in stats["bitwidths"]]
    results_stats = stats["results_stats"]

    _figure_01_compression_ratio(dimensions, bitwidths, results_stats, figures_dir)
    _figure_02_padding_overhead(dimensions, bitwidths, results_stats, figures_dir)
    _figure_03_packed_bytes(dimensions, bitwidths, results_stats, figures_dir)
    _figure_04_latency(dimensions, bitwidths, results_stats, figures_dir)


def _finish_figure(fig: Figure, figures_dir: Path, filename: str) -> None:
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(str(figures_dir / filename))
    plt.close(fig)


def _plot_metric(
    ax: Axes,
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    results_stats: Mapping[str, Any],
    metric_key: str,
    ylabel: str,
) -> None:
    for bits in bitwidths:
        values = [results_stats[str(bits)][str(dim)][metric_key]["mean"] for dim in dimensions]
        ax.plot(dimensions, values, "o-", label=_bitwidth_label(bits))

    ax.set_xlabel("Dimension")
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False)
    ax.grid(True, alpha=0.3)


def _figure_01_compression_ratio(
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    fig.suptitle("Figure 01: Compression Ratio vs Dimension", fontweight="bold")
    _plot_metric(
        ax,
        dimensions,
        bitwidths,
        results_stats,
        "compression_ratio_uint8",
        "Compression ratio vs uint8",
    )
    ax.set_ylim(0, max(8.0 / bits for bits in bitwidths) * 1.1)
    _finish_figure(fig, figures_dir, "figure_01_compression_ratio.png")


def _figure_02_padding_overhead(
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    fig.suptitle("Figure 02: Padding Overhead", fontweight="bold")
    _plot_metric(
        ax,
        dimensions,
        bitwidths,
        results_stats,
        "padding_overhead_pct",
        "Padding overhead (%)",
    )
    ax.set_ylim(0, None)
    _finish_figure(fig, figures_dir, "figure_02_padding_overhead.png")


def _figure_03_packed_bytes(
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    fig.suptitle("Figure 03: Packed Bytes per Vector", fontweight="bold")
    _plot_metric(
        ax,
        dimensions,
        bitwidths,
        results_stats,
        "packed_bytes_per_vector",
        "Packed bytes",
    )
    ax.set_ylim(0, None)
    _finish_figure(fig, figures_dir, "figure_03_packed_bytes.png")


def _figure_04_latency(
    dimensions: Sequence[int],
    bitwidths: Sequence[int],
    results_stats: Mapping[str, Any],
    figures_dir: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    fig.suptitle("Figure 04: Pack and Unpack Latency", fontweight="bold")

    for bits in bitwidths:
        pack_values = [
            results_stats[str(bits)][str(dim)]["pack_latency_us"]["mean"] for dim in dimensions
        ]
        unpack_values = [
            results_stats[str(bits)][str(dim)]["unpack_latency_us"]["mean"] for dim in dimensions
        ]
        ax.plot(dimensions, pack_values, "o-", label=f"{_bitwidth_label(bits)} pack")
        ax.plot(dimensions, unpack_values, "s--", label=f"{_bitwidth_label(bits)} unpack")

    ax.set_xlabel("Dimension")
    ax.set_ylabel("Latency (us per vector)")
    ax.legend(frameon=False, ncol=2)
    ax.grid(True, alpha=0.3)
    _finish_figure(fig, figures_dir, "figure_04_latency.png")
