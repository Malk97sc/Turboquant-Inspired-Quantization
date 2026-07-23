from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from common.plotting.publication_style import configure_style

METHOD_LABELS = {
    "fp32": "FP32",
    "pq": "PQ",
    "opq": "OPQ",
    "turboquant": "TurboQuant",
    "turboquant_plus": "TurboQuant+",
}


def create_faiss_evaluation_figures(stats: dict, output_dir: Path) -> None:
    configure_style()
    figures_dir = Path(output_dir) / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    methods = stats["methods"]
    results = stats["results_stats"]
    _plot_recall(methods, results, figures_dir)
    _plot_latency(methods, results, figures_dir)
    _plot_storage(methods, results, figures_dir)
    _plot_quality_storage(methods, results, figures_dir)


def _labels(methods: list[str]) -> list[str]:
    return [METHOD_LABELS[method] for method in methods]


def _save(fig, figures_dir: Path, filename: str) -> None:
    fig.tight_layout()
    fig.savefig(figures_dir / filename)
    plt.close(fig)


def _plot_recall(methods: list[str], results: dict, figures_dir: Path) -> None:
    cutoffs = [1, 10, 100]
    positions = np.arange(len(methods))
    width = 0.24
    fig, ax = plt.subplots(figsize=(11, 5.5))

    for offset, cutoff in enumerate(cutoffs):
        values = [results[method]["recall_at"][str(cutoff)] for method in methods]
        ax.bar(positions + (offset - 1) * width, values, width, label=f"Recall@{cutoff}")

    ax.set_title("Figure 01: FAISS Retrieval Recall")
    ax.set_xticks(positions, _labels(methods))
    ax.set_ylabel("Recall")
    ax.set_ylim(0.0, 1.05)
    ax.legend(frameon=False, ncol=3)
    _save(fig, figures_dir, "figure_01_recall.png")


def _plot_latency(methods: list[str], results: dict, figures_dir: Path) -> None:
    values = [results[method]["latency_ms_per_query"]["mean"] for method in methods]
    errors = [results[method]["latency_ms_per_query"]["std"] for method in methods]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.bar(_labels(methods), values, yerr=errors, capsize=4)
    ax.set_title("Figure 02: Batched Search Latency")
    ax.set_ylabel("Milliseconds per query")
    _save(fig, figures_dir, "figure_02_search_latency.png")


def _plot_storage(methods: list[str], results: dict, figures_dir: Path) -> None:
    compact = [results[method]["compact_storage_bytes"] / 2**20 for method in methods]
    resident = [results[method]["resident_index_bytes"] / 2**20 for method in methods]
    positions = np.arange(len(methods))
    width = 0.36
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.bar(positions - width / 2, compact, width, label="Compact representation")
    ax.bar(positions + width / 2, resident, width, label="FAISS resident index")
    ax.set_title("Figure 03: Storage and Resident Index Footprint")
    ax.set_xticks(positions, _labels(methods))
    ax.set_ylabel("MiB")
    ax.legend(frameon=False)
    _save(fig, figures_dir, "figure_03_memory_footprint.png")


def _plot_quality_storage(methods: list[str], results: dict, figures_dir: Path) -> None:
    annotation_offsets = {
        "fp32": (-20, 8),
        "pq": (6, -15),
        "opq": (6, 8),
        "turboquant": (6, -15),
        "turboquant_plus": (6, 8),
    }
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for method in methods:
        storage_mib = results[method]["compact_storage_bytes"] / 2**20
        recall = results[method]["recall_at"]["10"]
        ax.scatter(storage_mib, recall, s=75)
        ax.annotate(
            METHOD_LABELS[method],
            (storage_mib, recall),
            xytext=annotation_offsets[method],
            textcoords="offset points",
        )

    ax.set_title("Figure 04: Recall@10 vs Compact Storage")
    ax.set_xlabel("Compact storage (MiB)")
    ax.set_ylabel("Recall@10")
    ax.set_ylim(0.0, 1.05)
    _save(fig, figures_dir, "figure_04_quality_storage_tradeoff.png")
