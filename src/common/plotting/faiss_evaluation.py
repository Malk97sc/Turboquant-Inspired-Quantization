from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from common.plotting.publication_style import configure_style
from common.retrieval import ResultSummary

METHOD_LABELS = {
    "fp32": "FP32",
    "pq": "PQ",
    "opq": "OPQ",
    "turboquant": "TurboQuant",
}


def create_faiss_evaluation_figures(summaries: Sequence[ResultSummary], output_dir: Path) -> None:
    """Plot rate-matched recall, latency, storage, and quality/storage frontiers."""
    configure_style()
    root_figures_dir = output_dir / "figures"
    root_figures_dir.mkdir(parents=True, exist_ok=True)
    dimensions = sorted({summary["dimension"] for summary in summaries})

    for dimension in dimensions:
        dimension_summaries = [
            summary for summary in summaries if summary["dimension"] == dimension
        ]
        figures_dir = (
            root_figures_dir if len(dimensions) == 1 else root_figures_dir / f"{dimension}d"
        )
        figures_dir.mkdir(parents=True, exist_ok=True)
        _plot_recall(dimension_summaries, figures_dir, dimension)
        _plot_latency(dimension_summaries, figures_dir, dimension)
        _plot_storage(dimension_summaries, figures_dir, dimension)
        _plot_quality_storage(dimension_summaries, figures_dir, dimension)


def _method_points(summaries: Sequence[ResultSummary], method: str) -> list[ResultSummary]:
    return sorted(
        (summary for summary in summaries if summary["method"] == method),
        key=lambda summary: summary["bits_per_vector"],
    )


def _save(figure: Figure, figures_dir: Path, filename: str) -> None:
    figure.tight_layout()
    figure.savefig(figures_dir / filename)
    plt.close(figure)


def _plot_recall(summaries: Sequence[ResultSummary], figures_dir: Path, dimension: int) -> None:
    figure, axis = plt.subplots(figsize=(10, 5.5))
    for method in ("pq", "opq", "turboquant"):
        points = _method_points(summaries, method)
        rates = [point["bits_per_vector"] for point in points]
        means = [point["recall_at"]["10"]["mean"] for point in points]
        errors = [
            point["recall_at"]["10"]["ci95_high"] - mean
            for point, mean in zip(points, means, strict=True)
        ]
        axis.errorbar(rates, means, yerr=errors, marker="o", capsize=3, label=METHOD_LABELS[method])
    axis.set_title(f"Figure 01: Rate-Matched Retrieval Recall (d={dimension})")
    axis.set_xlabel("Nominal bits per vector")
    axis.set_ylabel("Recall@10")
    axis.set_ylim(0.0, 1.05)
    axis.legend(frameon=False)
    _save(figure, figures_dir, "figure_01_recall.png")


def _plot_latency(summaries: Sequence[ResultSummary], figures_dir: Path, dimension: int) -> None:
    figure, axis = plt.subplots(figsize=(10, 5.5))
    for method in ("pq", "opq", "turboquant"):
        points = _method_points(summaries, method)
        means = [point["latency_ms_per_query"]["mean"] for point in points]
        axis.plot(
            [point["bits_per_vector"] for point in points],
            means,
            marker="o",
            label=METHOD_LABELS[method],
        )
        axis.fill_between(
            [point["bits_per_vector"] for point in points],
            [point["latency_ms_per_query"]["ci95_low"] for point in points],
            [point["latency_ms_per_query"]["ci95_high"] for point in points],
            alpha=0.15,
        )
    axis.set_title(f"Figure 02: End-to-End Search Latency (d={dimension})")
    axis.set_xlabel("Nominal bits per vector")
    axis.set_ylabel("Milliseconds per query")
    axis.legend(frameon=False)
    _save(figure, figures_dir, "figure_02_search_latency.png")


def _plot_storage(summaries: Sequence[ResultSummary], figures_dir: Path, dimension: int) -> None:
    methods = ("pq", "opq", "turboquant")
    rates = sorted(
        {summary["bits_per_vector"] for summary in summaries if summary["method"] != "fp32"}
    )
    positions = np.arange(len(rates), dtype=np.float64)
    width = 0.24
    figure, axis = plt.subplots(figsize=(11, 5.5))
    for offset, method in enumerate(methods):
        points = _method_points(summaries, method)
        resident = [point["resident_index_bytes"]["mean"] / 2**20 for point in points]
        axis.bar(
            positions + (offset - 1) * width,
            resident,
            width,
            label=METHOD_LABELS[method],
        )
    axis.set_title(f"Figure 03: Resident Index Footprint (d={dimension})")
    axis.set_xticks(positions, [str(rate) for rate in rates])
    axis.set_xlabel("Nominal bits per vector")
    axis.set_ylabel("MiB")
    axis.legend(frameon=False)
    _save(figure, figures_dir, "figure_03_memory_footprint.png")


def _plot_quality_storage(
    summaries: Sequence[ResultSummary], figures_dir: Path, dimension: int
) -> None:
    figure, axis = plt.subplots(figsize=(9, 5.5))
    for method in ("pq", "opq", "turboquant"):
        points = _method_points(summaries, method)
        x_values = [point["resident_index_bytes"]["mean"] / 2**20 for point in points]
        y_values = [point["recall_at"]["10"]["mean"] for point in points]
        axis.errorbar(
            x_values,
            y_values,
            yerr=[
                point["recall_at"]["10"]["ci95_high"] - mean
                for point, mean in zip(points, y_values, strict=True)
            ],
            marker="o",
            capsize=3,
            label=METHOD_LABELS[method],
        )
    axis.set_title(f"Figure 04: Recall@10 vs Resident Footprint (d={dimension})")
    axis.set_xlabel("Resident index size (MiB)")
    axis.set_ylabel("Recall@10")
    axis.set_ylim(0.0, 1.05)
    axis.legend(frameon=False)
    _save(figure, figures_dir, "figure_04_quality_storage_tradeoff.png")
